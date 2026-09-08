from __future__ import annotations
from typing import Any
import numpy as np


def protocol_profile(storage, row: int) -> dict[str, Any]:
    r=int(row)
    expr=np.asarray(storage.node_expressed[r],dtype=bool)
    inp=np.asarray(storage.node_input_port[r],dtype=np.int32)
    ing=np.asarray(storage.node_input_gate[r],dtype=np.float64)
    tr=np.asarray(storage.node_trace_port[r],dtype=np.int32)
    trg=np.asarray(storage.node_trace_gate[r],dtype=np.float64)
    input_nodes=np.flatnonzero(expr&(inp>=87)&(inp<=110)&(np.abs(ing)>1e-8))
    trace_nodes=np.flatnonzero(expr&(tr>=0)&(tr<24)&(np.abs(trg)>1e-8))
    input_by_node={int(n):int(inp[n]-87) for n in input_nodes.tolist()}
    trace_by_node={int(n):int(tr[n]) for n in trace_nodes.tolist()}
    input_coordinates=sorted(set(input_by_node.values()))
    trace_coordinates=sorted(set(trace_by_node.values()))
    protocol_coordinates=sorted(set(input_coordinates)&set(trace_coordinates))
    same_node=[
        {'node':int(n),'coordinate':int(input_by_node[n])}
        for n in sorted(set(input_by_node)&set(trace_by_node))
        if input_by_node[n]==trace_by_node[n]
    ]
    return {
        'input_coordinates':input_coordinates,
        'trace_coordinates':trace_coordinates,
        'protocol_coordinates':protocol_coordinates,
        'same_node_protocol':same_node,
        'has_input':bool(input_coordinates),'has_trace':bool(trace_coordinates),
        'protocol_present':bool(protocol_coordinates),'same_node_protocol_present':bool(same_node),
    }


def compare_protocol(parent:dict[str,Any], child:dict[str,Any])->dict[str,Any]:
    p=set(int(x) for x in parent['protocol_coordinates'])
    c=set(int(x) for x in child['protocol_coordinates'])
    retained=sorted(p&c); lost=sorted(p-c); gained=sorted(c-p)
    return {
        'parent_protocol_present':bool(p),'child_protocol_present':bool(c),
        'retained_coordinates':retained,'lost_coordinates':lost,'gained_coordinates':gained,
        'protocol_retained':bool(p) and not lost,
        'protocol_exact_retained':bool(p) and p==c,
        'protocol_lost':bool(p) and not c,
        'de_novo_protocol_formed':not p and bool(c),
        'protocol_signature_exact':(
            parent['input_coordinates']==child['input_coordinates']
            and parent['trace_coordinates']==child['trace_coordinates']
            and parent['same_node_protocol']==child['same_node_protocol']
        ),
    }
