#import "lib/lib.typ": *
#import "@preview/consketcher:0.2.0": *
#show: chapter-style.with(title: "传感融合", info: info)

#note[
  本章属于第三段“面向应用”，用到 03、04 章的滤波器；所用的 Gaussian 乘积公式在 03 章已给出标量形式，本章第 1 节又写出多元形式，二者是特例与推广的关系。只关心融合公式的读者可直接读本章第 1、2 节，不依赖 09 章的粒子滤波。
]

= 铺垫

== Gaussian 乘积分布

#theorem[
  对$m$个 Gaussian 分布，其积分布的参数如下
  $
    σ_(N)^2 = frac(1, sum_(i=1)^m 1 / σ_i^2)\
    μ_(N) = σ_(N)^2 sum_(i=1)^m frac(μ_i, σ_i^2)
  $
]

#figure(
  image("images/gaussian-prod.png", width: 40%),
  caption: "Gaussian 分布之积分布",
)

上式是标量（$n = 1$）情形；当量测为 $n$ 维向量时，需要用到下面的多元 Gaussian 乘积公式，其结构与标量形式一致——按精度矩阵（协方差之逆）加权。

#theorem[
  $n$维 Gaussian 分布的 PDF 为
  $
    p(𝒙) = frac(1, sqrt((2pi)^n |𝜮|)) exp(- 1/2 (𝒙 - 𝝁)^⊤ 𝜮^(-1) (𝒙 - 𝝁))
  $
  其中，
  - $𝝁$为均值向量
  - $𝜮$为协方差矩阵
]

#theorem[
  $m$个$n$维 Gaussian 分布$𝒩(𝝁_i, 𝜮_i)$的归一化乘积仍为 Gaussian，其精度矩阵与均值为
  $
    𝜮_N^(-1) = sum_(i=1)^m 𝜮_i^(-1), quad
    𝝁_N = 𝜮_N sum_(i=1)^m 𝜮_i^(-1) 𝝁_i
  $
]

#figure(
  image("images/fusion-radar.png", width: 40%),
  caption: "两站雷达融合",
)

= 常用策略

== 策略1：量测融合

量测融合是最常用的数据融合方法。通常，它由配备多个传感器的系统使用。

#let fusion_measure = diagram(
  spacing: (2em, 2em),
  node-stroke: 0.7pt,
  mark-scale: 90%,
  let line = 0,
  let line2 = -1,
  let start = 0,
  let (predict, delay, update, fusion) = (
    (start, line),
    (start + 2, line),
    (start + 4, line),
    (start + 4, line2),
  ),
  let (output, output2) = (
    (start + 5.5, line),
    (start + 4.8, line),
  ),
  let (input1, input2) = (
    (start + 3, line2),
    (start + 5, line2),
  ),
  rnode(predict, text("Predict", size: 0.9em)),
  rnode(delay, text("Unit Delay", size: 0.9em)),
  rnode(update, text("Update", size: 0.9em)),
  rnode(fusion, text("Fusion", size: 0.9em)),
  node(input1, $𝒛_k^1$, stroke: 0pt),
  node(input2, $𝒛_k^2$, stroke: 0pt),

  arrow(predict, delay, $hat(𝒙)_(k+1|k)$),
  arrow(delay, update, $hat(𝒙)_(k|k-1)$),
  arrow(fusion, update, $𝒛_k$),
  arrow(update, output, $hat(𝒙)_k$),
  uturn2(output2, predict, "", height: 1),
  arrow(input1, fusion, ""),
  arrow(input2, fusion, ""),
)

#figure(fusion_measure, caption: "量测融合")

对$m$个传感器量测$𝒛_k^1, …, 𝒛_k^m$，设其噪声相互独立、协方差分别为$𝑹_k^1, …, 𝑹_k^m$。由 Gaussian 乘积公式，融合后的量测及其协方差为

$
  𝑹_k^(-1) = sum_(i=1)^m (𝑹_k^i)^(-1), quad
  𝒛_k = 𝑹_k sum_(i=1)^m (𝑹_k^i)^(-1) 𝒛_k^i
$

传统的 Kalman 滤波接收这个融合量测$(𝒛_k, 𝑹_k)$。两个传感器时，也可写成序贯/显式形式：

$
  𝒛_k = 𝒛_k^((1)) + 𝑹_k^((1)) (𝑹_k^((1)) + 𝑹_k^((2)))^(-1)(𝒛_k^((2)) - 𝒛_k^((1)))
$

其融合协方差为$𝑹_k = ((𝑹_k^((1)))^(-1) + (𝑹_k^((2)))^(-1))^(-1)$。实际实现中也可把两路量测依次送入标准 KF 更新，避免显式求逆。

== 策略2：状态融合

某些应用程序涉及执行相同任务的不同传感器系统。如几个地理分布的雷达可以跟踪相同的目标。

- 每个雷达都使用 Kalman 滤波创建一个单独的目标轨道。
- 外部系统可以接收雷达的轨道，并计算具有更高位置精度的统一轨道。
状态融合也称航迹融合（track-to-track fusion）。

#let fusion_status = diagram(
  spacing: (2em, 2em),
  node-stroke: 0.7pt,
  mark-scale: 90%,
  let line = 0,
  let line2 = 1.6,
  let line1 = (line + line2) / 2,
  let start = 0,
  let (predict, delay, update) = (
    (start, line),
    (start + 2, line),
    (start + 4, line),
  ),
  let (O, O1) = (
    (start + 4.8, line),
    (start + 5.5, line),
  ),
  let (predict2, delay2, update2) = (
    (start + 0, line2),
    (start + 2, line2),
    (start + 4, line2),
  ),
  let (O2, O12) = (
    (start + 4.8, line2),
    (start + 5.5, line2),
  ),
  let (input1, input2) = (
    (start + 3.5, line1 - 0.1),
    (start + 4.5, line1 + 0.1),
  ),
  let (fusion_status, fusion) = (
    (start + 6, line1),
    (start + 7, line1),
  ),

  rnode(predict, text("Predict", size: 0.9em)),
  rnode(delay, text("Unit Delay", size: 0.6em)),
  rnode(update, text("Update", size: 0.9em)),
  rnode(delay2, text("Unit Delay", size: 0.6em)),
  rnode(predict2, text("Predict", size: 0.9em)),
  rnode(update2, text("Update", size: 0.9em)),
  node(input1, $𝒛_k^1$, stroke: 0pt),
  node(input2, $𝒛_k^2$, stroke: 0pt),
  arrow(predict, delay, $hat(𝒙)_(k+1|k)$),
  arrow(delay, update, $hat(𝒙)_(k|k-1)^1$),
  segment(update, O1, $hat(𝒙)_k^1$, label-side: right),
  uturn2(O, predict, "", height: -1),
  arrow(input1, update, "", corner: left),
  arrow(predict2, delay2, $hat(𝒙)_(k+1|k)$),
  arrow(delay2, update2, $hat(𝒙)_(k|k-1)$),
  segment(update2, O12, $hat(𝒙)_k^2$),
  uturn2(O2, predict2, "", height: 1),
  arrow(input2, update2, "", corner: left),
  node(fusion_status, text($⊕$, size: 1.5em), stroke: 0pt),
  arrow(O1, fusion_status, "", corner: right),
  arrow(O12, fusion_status, "", corner: left),
  arrow(fusion_status, fusion, $hat(𝒙)_k$),
)

#figure(fusion_status, caption: "状态融合")

当两个航迹估计误差之间的互协方差可以忽略时，状态融合就是两个随机向量$hat(𝒙)_k^((1))$和$hat(𝒙)_k^((2))$的 Gaussian 融合：

$
  hat(𝒙)_k = hat(𝒙)_k^((1)) + 𝑷_k^((1)) (𝑷_k^((1)) + 𝑷_k^((2)))^(-1)(hat(𝒙)_k^((2)) - hat(𝒙)_k^((1)))
$

融合协方差为

$
  𝑷_k = ((𝑷_k^((1)))^(-1) + (𝑷_k^((2)))^(-1))^(-1)
$

两条航迹的估计误差不一定独立：由于共享目标的过程噪声（以及可能共享的量测噪声），它们往往相关。若忽略这种相关而直接使用上式，融合结果可能过度自信，位置精度甚至低于单传感器航迹。因此在组合状态估计时必须考虑互协方差。

相关状态融合参考 Chang 等的方法@changOptimalTracktoTrackFusion1997，即

$
  hat(𝒙)_k = hat(𝒙)_k^((1)) + (𝑷_k^((1)) - 𝑷_k^((12))) (𝑷_k^((1)) + 𝑷_k^((2)) - 𝑷_k^((12)) - 𝑷_k^((21)))^(- 1) ( hat(𝒙)_k^((2)) - hat(𝒙)_k^((1)) )
$

其中，$𝑷_k^((12)) = (𝑷_k^((21)))^⊤$为$hat(𝒙)_k^((1))$和$hat(𝒙)_k^((2))$之间的互协方差，其递推公式为
$
  𝑷_k^((12)) = & (𝑰 - 𝑲_k^((1)) 𝑯_k^((1))) 𝑭_k 𝑷_(k-1|k-1)^((12)) 𝑭_k^⊤ (𝑰 - 𝑲_k^((2)) 𝑯_k^((2)))^⊤ \

             + & (𝑰 - 𝑲_k^((1)) 𝑯_k^((1))) 𝑮_k 𝑴 𝑮_k^⊤ (𝑰 - 𝑲_k^((2)) 𝑯_k^((2)))^⊤
$
其中 $𝑴$ 为两条航迹共享的驱动噪声协方差（与 05 章的 $σ_a^2$、11 章的 $𝑴$ 同义），$𝑮_k 𝑴 𝑮_k^⊤$ 才是映射到状态空间后的过程噪声协方差（对应 05 章的 $𝑸_k = 𝑮_k σ_a^2 𝑮_k^⊤$）。若把状态空间过程噪声协方差直接记作 $𝑸_k$，则噪声项应写成 $(𝑰 - 𝑲_k^((1)) 𝑯_k^((1))) 𝑸_k (𝑰 - 𝑲_k^((2)) 𝑯_k^((2)))^⊤$，不要再外乘 $𝑮_k$。

@bar-shalomEffectCommonProcess1986 指出，在考虑两条航迹的互相关后，融合估计的不确定区域约为单传感器不确定区域的 70%；若错误地按独立假设处理，则约为 50%。也就是说，忽略相关性会使融合器过度自信、给出偏小的不确定区域。

#table(
  columns: (auto,) * 2,
  inset: (x: 0.6em, y: 0.4em),
  align: (left + horizon, left + horizon),
  stroke: table-three-line(rgb("000")),
  [量测融合], $𝑹_k^(-1) = sum_(i=1)^m (𝑹_k^i)^(-1), quad 𝒛_k = 𝑹_k sum_(i=1)^m (𝑹_k^i)^(-1) 𝒛_k^i$,
  [双传感器序贯形式], $𝒛_k = 𝒛_k^((1)) + 𝑹_k^((1)) (𝑹_k^((1)) + 𝑹_k^((2)))^(-1)(𝒛_k^((2)) - 𝒛_k^((1)))$,
  [独立状态融合], $hat(𝒙)_k = hat(𝒙)_k^((1)) + 𝑷_k^((1)) (𝑷_k^((1)) + 𝑷_k^((2)))^(-1)(hat(𝒙)_k^((2)) - hat(𝒙)_k^((1)))$,
  [融合协方差], $𝑷_k = ((𝑷_k^((1)))^(-1) + (𝑷_k^((2)))^(-1))^(-1)$,
  [相关融合（Chang）], $hat(𝒙)_k = hat(𝒙)_k^((1)) + (𝑷_k^((1)) - 𝑷_k^((12))) (𝑷_k^((1)) + 𝑷_k^((2)) - 𝑷_k^((12)) - 𝑷_k^((21)))^(-1)(hat(𝒙)_k^((2)) - hat(𝒙)_k^((1)))$,
  [互协方差递推], $𝑷_k^((12)) = (𝑰 - 𝑲_k^((1)) 𝑯_k^((1))) 𝑭_k 𝑷_(k-1|k-1)^((12)) 𝑭_k^⊤ (𝑰 - 𝑲_k^((2)) 𝑯_k^((2)))^⊤ + (𝑰 - 𝑲_k^((1)) 𝑯_k^((1))) 𝑮_k 𝑴 𝑮_k^⊤ (𝑰 - 𝑲_k^((2)) 𝑯_k^((2)))^⊤$,
)


= 练习

  + 两传感器对同一标量的量测为 $z_k^1 = 10.2$、$z_k^2 = 9.8$，噪声方差 $r^1 = 1$、$r^2 = 4$，求融合量测与融合方差，并验证融合方差小于任一单传感器方差。
  + 说明当互协方差 $𝑷_k^((12)) = 0$（且 $𝑷_k^((21)) = 0$）时，相关状态融合公式如何退化为独立状态融合公式。
  + 文献结论常被转述为“融合后不确定区域减少 70%”。这里的 70% 指面积还是直径？若面积变为单传感器的 70%，对应的误差标准差变为原来的多少？忽略互相关时为何会给出偏小的不确定区域？

#bibliography("lib/track.bib", title: "参考文献", style: "future-science")
