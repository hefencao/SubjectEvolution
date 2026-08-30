# Sampled-policy cross-owner policy-phase causal trace V1

状态：**COMPLETE_DIAGNOSTIC / 16/16 complete / 0 invalid / 0 censor / no Selection verdict**

冻结 target：`14048a11ccf03cac8140b78426fac22a16e170ba46d6635042ed0755a376e2f0`

## 1. 执行完整性

formal source commit：`d4cc74ddd8cdc34041f7d85435b1c20e536f9f14`。

- fresh worlds：`287201..287216`；
- `--max-workers 16`；
- runner RC=0；
- 16 final worlds / 0 partial；
- 16 `observation_report.json` / 16 `world_manifest.json`；
- child stderr 非空数=0；controller stderr=0 bytes；
- independent raw-only assessor 仅调用一次，RC=0，stderr=0 bytes。

## 2. 冻结结果

16/16 worlds 都找到 generation>=1 first persistent write opportunity 并完成 exact one-tick learned/neutral trace；无 censor，无 invalid。

first-layer 分布：

| first layer | worlds |
|---|---:|
| `subject_vm_logits` | 11 |
| `none` | 5 |

11 个出现差异的world中：

- **11/11 first divergent owner就是treated stable owner**；
- **0/11 first divergent owner是cross-owner**；
- 差异从 `subject_vm_logits` 继续传播到 `combined_logits`、`masked_logits`、`probabilities`、`cumulative_probabilities`；
- exact sampling identity/key/draw未先发生异常；
- 该 one-tick窗口内 **0/16 sampled Action divergence**；
- 该 one-tick窗口内 **0/16 canonical intent divergence**。

另5个world在这一tick没有任何policy-phase divergence。

因此 fresh V1 没有复现 v0.361 的“treated X未变而cross-owner Y先发生canonical Action divergence”。它给出的正面定位是：当learned-state cut在第一tick可见时，最早差异稳定地出现在**treated owner自身的SubjectVM policy contribution层**，而不是genetic/RNG/cross-owner层。

这并不证明 v0.361 历史 mismatch 不可能发生；V1只观察一个post-intervention tick，而且11个logit effect都没有跨过该tick的categorical sample边界。因而当前剩余最便宜的问题是：**在后续少量ticks内，treated-owner logit effect第一次变成sampled Action/canonical intent差异时，first Action owner是否仍是treated owner。**

## 3. claim boundary

本结果只关闭 one-tick policy-phase identifiability：

- 不构成 Selection qualification；
- 不恢复/重评/重跑152xxx；
- 不把cross-owner divergence定义成mediation；
- 不证明distributed causal ownership；
- 不准入latent ownership或correlated mutation；
- 不改变same-owner B2；
- 不授权baseline promotion或catalytic screening。

不应直接进入完整B3/B4：one-tick中还没有出现Action-level manifestation。下一步优先 fresh bounded multi-tick trace，直到首个sampled Action/canonical intent divergence或预注册短horizon结束；仍不包含fitness/reproduction endpoint。

## 4. artifact identities

- panel canonical SHA：`eb20ebe03c61871ba0e99465178c59ba209dc0aca1e62a14cdead3702a9eef4d`
- panel file SHA：`5583af0f8c28f30e648889093dda0712ca48f01bd6cbe28afeeb8af5104b23ba`
- artifact manifest canonical SHA：`4431ce959182635751763b58b8715cb0a9721f8d862993defc02abe9430399a2`
- artifact manifest file SHA：`70605f787ed48cf5da8c4ff2972e19a15f599ec7f8cfc80cc7de3c1c5e264918`
- controller stdout SHA：`d8eb1fac61e5cd61fe230e42a760b9e7f43d3760763038aa1ea61c891bb42da6`
- controller stderr SHA：`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- assessor stdout SHA：`206ce5a4c81424e5a83f562b788f532b2ec0b1b5279b8818d3cd8fc6eee3fe48`
- assessor stderr SHA：`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
