from __future__ import annotations
from collections import Counter
from dataclasses import asdict
from types import MethodType
import numpy as np


def families(cfg):
    a=cfg.activation;r=cfg.thought_event.recall.request_emission
    return {
        'entity':tuple(a.entity_reference_token_ports),'relation':tuple(a.relation_reference_token_ports),
        'item':tuple(a.objective_item_reference_token_ports),'action':tuple(a.candidate_action_token_ports),
        'argument':tuple(a.candidate_argument_token_ports),'query':tuple(r.query_token_ports),
    }


def reconstruct_record(record,storage,row:int):
    width=int(storage.cfg.trace.token_width);token=np.zeros(width,dtype=np.float32);parts=[]
    for node in record['node_activations']:
        n=int(node['node_index']);port=int(storage.node_trace_port[row,n]);gate=float(storage.node_trace_gate[row,n]);value=float(node['node_value'])
        if port<0:continue
        contribution=np.float32(value*gate);before=np.float32(token[port]);token[port]+=contribution
        parts.append({'node_index':n,'trace_port':port,'float32_contribution':float(contribution),'port_running_sum_before':float(before),'port_running_sum_after':float(token[port])})
    np.clip(token,-float(storage.cfg.trace.token_clip),float(storage.cfg.trace.token_clip),out=token)
    return token,parts


class Accumulator:
    def __init__(self,cfg):
        self.f=families(cfg);self.calls=0;self.rows=0;self.family={k:Counter() for k in self.f};self.co=Counter();self.ordinal=Counter();self.candidate=Counter();self.route=Counter()
    def consume(self,runtime,result):
        if result.contribution_trace is None or result.thought_tokens is None:return
        storage=runtime.storage;assert storage is not None
        batch=result.contribution_trace;tokens=result.thought_tokens;tp=np.asarray(tokens.tokens,np.float32);pos={int(r):i for i,r in enumerate(tokens.rows.tolist())}
        cand=set();b=runtime.last_emitted_action_candidates
        if b is not None:cand={int(r) for r in np.asarray(b.rows,np.int32).tolist()}
        self.calls+=1
        for row,record in zip(batch.rows.tolist(),batch.records,strict=True):
            self.rows+=1;i=pos[int(row)];tok=tp[i];rebuilt,parts=reconstruct_record(record,storage,int(row))
            if not np.array_equal(rebuilt,tok):raise RuntimeError('candidate-time token reconstruction drift')
            op=result.emitted_cognition_operation
            if op is not None:
                op_pos={int(r):j for j,r in enumerate(np.asarray(op.rows,np.int32).tolist())};j=op_pos[int(row)]
                if not np.array_equal(np.asarray(op.operation_tokens[j],np.float32),tok):raise RuntimeError('operation/thought token drift')
                self.ordinal[int(op.cognition_ordinals[j])]+=1
            else:self.ordinal[0]+=1
            executed={int(n['node_index']) for n in record['node_activations']}
            active=np.asarray(storage.node_expressed[row],bool)&(np.asarray(storage.node_trace_port[row])>=0)&(np.asarray(storage.node_trace_gate[row])!=0)
            ports=np.asarray(storage.node_trace_port[row],np.int16);byport={}
            for q in parts:byport.setdefault(int(q['trace_port']),[]).append(float(q['float32_contribution']))
            positive_groups={}
            for name,pp in self.f.items():
                pset=set(map(int,pp));struct_nodes=[n for n in np.flatnonzero(active).tolist() if int(ports[n]) in pset];exec_nodes=[n for n in struct_nodes if n in executed];vals=[float(tok[p]) for p in pp]
                m=self.family[name];m['rows']+=1;m['structural']+=int(bool(struct_nodes));m['executed']+=int(bool(exec_nodes));m['nonzero']+=int(any(v!=0 for v in vals));m['positive']+=int(any(v>0 for v in vals));pc=sum(v>0 for v in vals);m['exact_one']+=int(pc==1);m['multi_positive']+=int(pc>1)
                cancellation=False
                for p in pp:
                    xs=byport.get(int(p),[])
                    if xs and any(x!=0 for x in xs) and np.float32(tok[p])==0:cancellation=True
                m['cancellation']+=int(cancellation);positive_groups[name]=pc
            self.co['action_entity']+=int(positive_groups['action']>0 and positive_groups['entity']>0)
            self.co['action_argument']+=int(positive_groups['action']>0 and positive_groups['argument']>0)
            self.co['action_relation']+=int(positive_groups['action']>0 and positive_groups['relation']>0)
            self.co['action_item']+=int(positive_groups['action']>0 and positive_groups['item']>0)
            self.co['action_entity_argument']+=int(positive_groups['action']>0 and positive_groups['entity']>0 and positive_groups['argument']>0)
            self.candidate['emitted']+=int(int(row) in cand);self.candidate['action_zero']+=int(positive_groups['action']==0);self.candidate['action_multi']+=int(positive_groups['action']>1);self.candidate['entity_zero']+=int(positive_groups['entity']==0);self.candidate['entity_single']+=int(positive_groups['entity']==1);self.candidate['entity_multi']+=int(positive_groups['entity']>1);self.candidate['argument_multi']+=int(positive_groups['argument']>1)
        a=runtime.last_candidate_route_accounting
        if a is not None:
            for key,val in asdict(a).items():
                if isinstance(val,int):self.route[key]+=int(val)
    def payload(self):
        return {'calls':self.calls,'rows':self.rows,'families':{k:dict(v) for k,v in self.family.items()},'coexpression':dict(self.co),'ordinals':{str(k):v for k,v in sorted(self.ordinal.items())},'candidate':dict(self.candidate),'route_accounting':dict(self.route),'full_node_tapes_persisted':False,'row_identity_lists_persisted':False}


class AggregateRecorder:
    def __init__(self,rt):self.rt=rt;self.original=rt.activate;self.acc=Accumulator(rt.cfg)
    def install(self):
        original=self.original;owner=self
        def wrapped(_self,**kw):
            k=dict(kw);k['contribution_trace_rows']=np.asarray(k['rows'],np.int32);res=original(**k);owner.acc.consume(owner.rt,res);return res
        self.rt.activate=MethodType(wrapped,self.rt)
    def restore(self):self.rt.activate=self.original
    def payload(self):return self.acc.payload()
