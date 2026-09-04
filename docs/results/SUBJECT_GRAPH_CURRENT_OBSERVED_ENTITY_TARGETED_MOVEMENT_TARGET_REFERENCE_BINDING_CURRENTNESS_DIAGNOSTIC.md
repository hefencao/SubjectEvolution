# Current-observed entity-targeted MOVE_SOCIAL target-reference binding/currentness diagnostic — frozen result

## Formal identity

- fresh seeds：`422101..422132`，32 sources；
- fixed window：1024 world steps/source，32,768 total；
- target canonical：`10480a3bb95da41e16a51fbc9ceddda953e31a9919e5ee18571362c27f090713`；
- target file SHA：`0131a7d319a29ff17ad25dbab75b1807e4253088de31a91458f482b262a14b4f`；
- source identities：87；
- assessment canonical：`37e121083be4f886d646fd747554281615415eb8ffa5c59d926ca2d3cbed9d97`；
- assessment file SHA：`b9501cd9e0cced9000ce388fc5ea3d667d73817839d06a3fa334fe6cfaafecb5`；
- artifact manifest canonical：`17eb8920a30a5a9559216ca81327b2e30399cc19289b37eec511015d06845f4f`；
- artifact manifest file SHA：`984dc751747da92cef5b738c96ca126e8d6126305a296ee6a19d5f326e2a8095`；
- artifact integrity：33/33 exact。

## Preregistered primary

classification：

`DIAGNOSTIC_COMPLETE_GRAPH_EXTERNAL_SELECTION_SUPPORT_BREADTH_SCARCER_THAN_EXTERNAL_REFERENCE_SUPPLY`

Among sources with any MOVE_SOCIAL candidate：

- MOVE_SOCIAL candidate support：29/32；
- same-record external-reference supply support：26/32；
- graph exact-one external-slot selection support：20/32；
- same-record external selection pointing to a present slot：12/32；
- direct external bound：12/32；
- external bound across all routes：12/32。

Relative to the 29 MOVE_SOCIAL-capable sources：

- supply breadth loss = 3 sources；
- graph external-selection breadth loss = 9 sources。

因此按冻结规则，**graph external-slot selection breadth 比 external-reference supply breadth 更稀缺**。这只是诊断性的source-support classification，不是causal repair rule。

`joint_alignment_gap_source_count=8` 使用预注册定义 `min(supply support, selection support) - joint support`；该数值本身不是集合交集证明，不得脱离per-source记录解释为单一原因。

## Row-level selection / binding secondary

MOVE_SOCIAL candidate rows：254,034。

- external-reference-any rows：140,286；
- current-external-reference-any rows：47,072；
- entity token zero：148,218；
- entity token exact-one：103,693；
- entity token multi：2,123；
- exact-one self selection：7,021；
- exact-one external-slot selection：96,672；
- selected external slot present：44,671；
- selected external slot empty：52,001。

因此在external-slot selection rows中，present约46.21%，empty约53.79%。该row-level coincidence不能重定义primary source-support classification。

## External binding route

external-bound MOVE_SOCIAL rows：44,671，source support=12。

- direct entity-port：44,671 rows / 12 sources；
- ObjectiveItem continuation：0；
- other：0。

因此本panel的external binding全部来自冻结primary所针对的direct entity-port route；alternate routes没有提供rescue evidence。

## Currentness / age secondary

External-bound rows：

- pre-bind current：2,066；
- pre-bind retained-only：42,605。

即约4.62% current、95.38% retained-only。

External-bound reference age histogram高度集中于：

- age 0：2,066（约4.62%）；
- age 1：42,071（约94.18%）；
- age >=2：534（约1.20%）。

External requested rows=1,714：

- age 0：63（约3.68%）；
- age 1：1,638（约95.57%）；
- age >=2：13（约0.76%）。

pre-bind currentness → movement current-observation cross：

- prebind-current and action-current：63；
- prebind-current but action-not-current：0；
- prebind-retained and action-current：0；
- prebind-retained and action-not-current：1,651。

因此action-time current-observation没有在“pre-bind已current”的external requests上造成额外损失；主要invalid external requests在pre-bind时已经是retained-only address。

## Ordinary Action / movement secondary

ordinary MOVE_SOCIAL match rows：

- unbound：5,673；
- external：1,714；
- self：383。

movement requested total=2,097，其中external=1,714、self=383。

external request：

- current-observed=63；
- valid=63；
- invalid=1,651。

frozen bearing cut totals：requested=2,097，current=63，valid=63，would-be-applied=63，steering-changed=63，invalid-target=2,034（其中还包含self/unusable等非external分量）。

## Self reference secondary

- MOVE_SOCIAL self-bound：7,021 rows / 6 sources；
- requested self：383 rows / 5 sources；
- movement target-is-self：383 rows / 5 sources。

self-reference不是external target capability，必须保持独立。

## Candidate-route accounting

- rows seen：6,025,218；
- emitted candidates：2,155,477；
- silent rows：2,428,889；
- ambiguous action rows：1,388,094；
- ambiguous argument rows：51,972；
- ObjectiveItem continuation rows/drops/conflicts：0/0/0。

这些是secondary accounting，不能重定义breadth primary。

## Claim boundary

本结果证明：在fresh422 recording-only panel中，external-reference supply在source breadth上广于graph external-slot selection；并且external-bound/request rows强烈集中于age=1 retained-only references，而pre-bind current external requests全部保持到movement current/valid。

本结果**不证明**应增加selector、调整24-tick retention、改变working-set slot policy、放宽exact-match、改变information channel/locality/movement/reproduction，也不证明target具有fitness或reproductive value。

contact effect未重新资格化；Selection/V7=false；policy/parameter repair未获授权。
