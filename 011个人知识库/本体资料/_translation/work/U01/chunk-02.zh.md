===== [原文第 51 页] =====

零维空间区域
**阐明**：零维空间区域是空间中的一个点。[037-001]
一维空间区域
**阐明**：一维空间区域是从空间中一点延伸至另一点的直线或直线的聚合体。[038-001]
**示例**：立方体形空间部分的棱。
一条线是一维空间区域。
二维空间区域（空间面积）
**阐明**：二维空间区域是具有两个维度的空间区域。[039-001]
**示例**：球形空间部分的表面、空间中一个无限薄的平面。
一个面是二维空间区域。
三维空间区域（空间体积）
**阐明**：三维空间区域是具有三个维度的空间区域。[040-001]
**示例**：立方体形的空间区域、球形的空间区域。
位置
occupies_spatial_region 关系
**定义**：独立连续体实体 c 在 t 时 occupies_spatial_region r，当且仅当：c 的每一部分在 t 时都占据 r 的某个部分，且 c 的任何部分在 t 时都不占据任何并非 r 之部分的空间区域 [041-002]
**定义域**：独立连续体
BFO 2.0 规范与用户指南

===== [原文第 52 页] =====

**值域**：空间区域
**示例**：阿蒙森（Amundsen）脚的一部分在（该时间区域内的某个时间点）1911 年 12 月 14 日 occupies_spatial_region 南极点
occupies_spatial_region 是独立连续体、它所占据的空间区域与时间三者之间的一个初始关系。这是一种精确定位的关系；b 的大小、形状、朝向与位置同 r 的大小、形状与位置精确吻合。因此，例如，若 b 的内部存在空腔，则 r 的内部就存在相应的孔洞。
显然，通常的用法所涉及的将不是精确定位的断言，而是更宽松的说法，例如：约翰在伦敦，玛丽在她的旅馆房间里，卡洛在他母亲的子宫里；这些说法所涉及的断言是用下文定义的 located_in 关系来表述的。
**公理**：每个区域 r 在一切时间都 occupies_spatial_region r。[042-002]
**公理**：若 b 在 t 时 occupies_spatial_region r 且 b′ 在 t 时 continuant_part_of b，则存在某个 r′，它在 t 时 continuant_part_of r，使得 b′ 在 t 时 occupies_spatial_region r′。[043-001]
located_in 关系
located_in 关系把并非空间区域的诸独立连续体联系起来。
**定义**：b 在 t 时 located_in c =定义 b 与 c 是独立连续体，且 b 在 t 时定位于其中的区域是 c 在 t 时定位于其中的区域的（真或不真的）continuant_part_of。[045-001]
两个独立连续体在某个时刻 t 由 located_in 关系相关联，当且仅当第一个在 t 时所占据的空间区域是第二个在 t 时所占据的空间区域的（真或不真的）continuant_part_of
**定义域**：独立连续体
**值域**：独立连续体
BFO 2.0 规范与用户指南

===== [原文第 53 页] =====

**示例**：你的手臂 located_in 你的身体；这个干细胞 located_in 这块骨髓；这部分可卡因 located_in 这部分血液；玛丽 located_in 萨尔茨堡；帝国大厦 located_in 纽约。
**公理**：located_in 是传递的。[046-001]
b 在 t 时 located_in c 且 c 在 t 时 located_in d，则 b 在 t 时 located_in d
**公理**：对任何独立连续体 b 与任何时间 t，存在某个空间区域 r，使得 b 在 t 时 located_in r。[134-001]
**公理**：对任何独立连续体 b 与任何时间 t，若 b 在 t 时 located_in r，则存在某个区域 r′，它 continuant_part_of r，且 b 在 t 时 occupies_spatial_region r′。[135-001]
对所有独立连续体 a 与 b 而言，部分关系蕴含定位关系。
**公理**：若 b 在 t 时 continuant_part_of c 且 b 是独立连续体，则 b 在 t 时 located_in c。[047-002]
场所与边界同样可以处于 located_in 关系之中，例如当我们说第五大道位于纽约，或者说法德边界的一段位于莱茵河谷时。
located_in 关系的问题案例
正如 [52] 所指出的，这一说明存在一些问题案例：例如，一只位于酒杯杯脚附近的昆虫会被算作 located_in 该酒杯；类似地，放在甜甜圈孔洞中的面包屑会被算作 located_in 该甜甜圈。简言之，located_in 的使用者应当采用一条直观的检验标准，大意是：若 b 并不在 c 的内部，而是处在附着于 c 外边界的某个孔洞或空腔之中，则仅当这个孔洞是 Casati 与 Varzi [52] 所定义意义上的可填充孔洞时，b located_in c 才成立。酒杯中杯状的孔洞在这个意义上是可填充的；而杯脚周围的凹形空间则不是。
BFO 2.0 规范与用户指南

===== [原文第 54 页] =====

链式规则
**公理**：对所有独立连续体 b、c、d：若 b 在 t 时 continuant_part_of c 且 c 在 t 时 located_in d，则 b 在 t 时 located_in d。[048-001]
**公理**：对所有独立连续体 b、c、d：若 b 在 t 时 located_in c 且 c 在 t 时 continuant_part_of d，则 b 在 t 时 located_in d。[049-001]
3.7 特定依存连续体
**定义**：b 是特定依存连续体 =定义 b 是连续体 & 存在某个并非空间区域的独立连续体 c，使得在 b 存在历程中的每一时刻 t，b 都 s-depends_on c。[050-003]
**定义**：b 是关系性特定依存连续体 =定义 b 是特定依存连续体，且存在 n > 1 个独立连续体 c₁, …, cₙ，它们
(1) 不是空间区域，
(2) 满足：对所有 1 ≤ i < j ≤ n，cᵢ 与 cⱼ 没有共同部分，
(3) 满足：对每个 1 ≤ i ≤ n，在 b 存在历程中的每一时刻 t，b 都 s-depends_on cᵢ [131-004]。
**示例**：单侧特定依存连续体的例子：这个西红柿的质量、一块五分熟烤菲力牛排中心部位的粉红色、这部分马苏里拉奶酪的气味、这条鱼腐烂的倾向、身为医生的角色、这颗心脏泵血的功能、这个孔洞的形状。
**示例**：关系性依存连续体（多个承载者）的例子：约翰对玛丽的爱、约翰与这尊雕像之间的所有权关系、约翰与其下属之间的权威关系。
约翰对他的雕像的所有权是所有权关系的一个实例；这种关系性依存连续体在某一时刻开始存在，并在之后某个时刻停止存在，例如由于雕像被毁。
BFO 所承认的特定依存连续体的子类型如下：
BFO 2.0 规范与用户指南

===== [原文第 55 页] =====

直观上，特定依存（s-依存）仅在下述情形成立：特定依存的一个或多个实体不具有物质部分。法庭上的被告拥有一个特定依存的角色，但他本人是一个人，因而并不是特定依存实体。
**公理**：若 b 在某时 s-depends_on 某物，则 b 不是物质实体。[052-001]
inheres_in 与 bearer_of 关系
**定义**：b 在 t 时 inheres_in c =定义 b 是依存连续体 & c 是并非空间区域的独立连续体 & b 在 t 时 s-depends_on c。[051-002]
**定义域**：特定依存连续体
**值域**：并非空间区域的独立连续体
寓于（inherence）是 s-depends_on 的一个子关系，成立于一个依存连续体与一个并非空间区域的独立连续体之间。既然依存连续体不能从一个独立连续体承载者迁移到另一个，那么由此可得：若 b 在某时 s-depends_on 独立连续体 c，则 b 在其存在的一切时间都 s-depends_on c。在这个意义上，寓于是冗余地带时间索引的。因此，inheres_in 不过就是 s-depends_on 关系在特定依存连续体与它们所依存的、并非空间区域的独立连续体之间成立时的情形。
BFO 2.0 规范与用户指南

===== [原文第 56 页] =====

例如，考虑 t 时寓于我嘴中的那个张开的殊相实例——彼时我正准备咬一口甜甜圈——随后在 t+1 时，当我咬下甜甜圈并开始咀嚼时，出现一个闭合的殊相实例。这个张开实例是短命的；说它在这一张开存在的一切时间都 s-depends_on 我的嘴，意思是：在这一短暂生命期间的一切时间。每当你握一次拳，你就造出一个新的（共相"拳头"的）实例。（每当你的手具有拳头形状的性质时，就产生共相"拳头形状性质"的一个新实例。）
**定义**：b 在 t 时 bearer_of c =定义 c 在 t 时 s-depends_on b & b 是并非空间区域的独立连续体。[053-004]
**定义域**：并非空间区域的独立连续体
**值域**：特定依存连续体
与寓于相对照，bearer_of 不是冗余地带时间索引的，因为 b 可以仅在 b 存在期间的某个时刻是某个 c 的承载者，而 c 却不能类似地仅在 c 存在期间的某些时刻寓于 b。
另见下文对 has_material_basis_in 的讨论。
没有更高阶的特定依存
BFO 不承认更高阶的共相（例如"共相"这个共相）。一切共相都由并非共相的实例实体所实例化。
类似地，BFO 不承认更高阶的特定依存。因此，不存在图 6 那种样式的特定依存结构：
BFO 2.0 规范与用户指南

===== [原文第 57 页] =====

[图：图 6：高阶依存：这里 c 是一个独立连续体，b 是依存于 c 的依存连续体，a 是依存于 b 而不依存于 c 的第二个依存连续体。图见原文档]
若 b 依存于 c 且 c 依存于 d，则必定获得如图 7 那样的结构：
[图：图 7：示例——（左）相互依存与（右）传递依存。图见原文档]
在相互依存的情形（图 7 左）中，b 与 c 都（单侧地）依存于 d，并且（相互地）彼此依存。
图 7 左侧那样的情形可称为相互特定依存连续体：
BFO 2.0 规范与用户指南

===== [原文第 58 页] =====

**示例**：相互特定依存连续体：这把钥匙打开这把锁的功能，与这把锁的"被这把钥匙打开"这一相互依存的倾向；在一次给定互动中由两个生物体分别扮演的捕食者角色与猎物角色之间的相互依存；化学反应中质子给体与质子受体之间的相互依存 [79]。
对 BFO 而言，例如，不存在角色的性质；类似地，也不存在性质的角色；然而，确实存在一些性质——例如某个容器中一团气体的压力性质与温度性质——它们既相互依存，又依存于其共同的承载者。
不存在性质的倾向，也不存在倾向的功能。有些倾向是功能，但没有哪个倾向拥有功能。也不存在过程本身会发生变化的高阶过程。（见下文"过程轮廓"一节。）在所有这类情形中，我们给 BFO 一致性本体开发者的建议是：在底层的物质承载者（即该事物，拉丁语 res）之中寻找相关的相对项，下文称之为"物质基础"。
因此，在某种意义上，性质的性质就是底层承载者的性质。例如，约翰手臂上红色的形状，并不是该红色的性质。它和红色本身一样，是手臂表面某一（约定）部分的性质。
以上内容可以总结如下：
**公理**：若 b 在 t 时 s-depends_on c 且 c 在 t 时 s-depends_on d，则 b 在 t 时 s-depends_on d。[054-002]
如图 7 所示的那类相互依存与传递链，最终都落实到某个并非空间区域的独立连续体之上。
**示例**：约翰作为玛丽丈夫的角色，依存于玛丽作为约翰妻子的角色，而两者都依存于那个以约翰与玛丽为成员部分、通过"已婚"这一关系性质而结合在一起的对象聚合体。
**定理**：若 b 在 t 时 s-depends_on 某物，则存在某个 c——它是独立连续体且不是空间区域——使得 b 在 t 时 s-depends_on c。[136-001]
BFO 2.0 规范与用户指南
===== [原文第 59 页] =====

注意，该定理也适用于发生体，意思是：每个并非时间区域或时空区域的发生体，都特定依存于某个并非空间区域的独立连续体。该定理不适用于场所与连续体约定边界，但可以借助一种或可称为"边界依存"的关系为它们表述一个类似的定理。要理解这里的含义，可以考虑一块长方体大理石。这块石料的表面是二维的边界，其棱是一维的，其角点是零维的。这些边界每一个都依存于该长方体，但这是在一种新的"依存"意义上。对象 b 的边界 a 边界依存于对象 b，当且仅当：必然地，a 仅当 b 存在、或存在 b 的某个把 a 作为部分包含在内的部分时，才能存在。要明白这里的问题所在，请想象大理石块内部有某个小胶囊，内盛极强的腐蚀性酸，正从内部逐渐蚀掉大理石。随着大理石被逐步破坏，其边界起初不受影响。只要该石块至少还存在某个把这些边界作为部分包含在内的部分，它们就将继续存在。既然这个剩余部分可以任意薄，那么在某种意义上，边界本身就具有零厚度。
性质
BFO 2.0 承认特定依存连续体的两大主要族群，即性质与可实现的依存连续体。（同样，对这一分类的穷尽性不作任何主张。）
溶解性要被实现或显现，需要一个溶解过程，该过程可以有某块固态的盐或糖作为参与者。与之对照，盐或糖的结晶性质不需要任何实现过程。
BFO 2.0 规范与用户指南

===== [原文第 60 页] =====

**阐明**：性质是这样一种特定依存连续体：与角色和倾向相对照，它不需要任何进一步的过程即被实现。[055-001]
**示例**：西红柿的颜色、这部分空气的环境温度、你腰围的长度、你鼻子的形状、你鼻孔的形状、这块金子的质量。
注意，在上述示例清单中，我们遇到了又一种依存类型，其关键在于：例如，西红柿的颜色在某种意义上依存于涉及光子的过程。这种依存类型在 BFO 2.0 规范中未作处理，但将来会予以处理。
性质是刚性共相：
**公理**：若一个实体在其存在的任一时刻是性质，则它在存在的每一时刻都是性质。[105-001]
**定义**：b 在 t 时 quality_of c =定义 b 是性质 & c 是并非空间区域的独立连续体 & b 在 t 时 s-depends_on c。[056-002]
**定义域**：性质
**值域**：并非空间区域的独立连续体
空间区域的性质仅限于大小与形状的性质。
关系性质
存在一些关系性质，它们以多个独立连续体作为其承载者 [6]。
**定义**：b 是关系性质 =定义 存在独立连续体 c、d 及某个时间 t：b 在 t 时 quality_of c & b 在 t 时 quality_of d。[057-001]
**定义**：b 是关系性质，当且仅当存在独立连续体 c、d 及某个时间 t，使得 b 是性质 & b 在 t 时 specifically_depends_on c & b 在 t 时 specifically_depends_on d
BFO 2.0 规范与用户指南

===== [原文第 61 页] =====

**示例**：婚姻纽带、一个爱的实例、一人与另一人之间的义务。
关系过程的例子，如亲吻或击打，将在下文讨论。
关系性质与一般性质一样，是独立自存的实体；关系过程（如亲吻或击打）同样是独立自存的实体。这意味着它们在实例层与共相层上都各有对应者。（这对 instance_of 或 part_of 之类的关系并不成立——对这类关系谈论实例是没有意义的。）
内在关系，如比较关系（大于、重于……），也不是独立自存的实体。
若约翰比玛丽高，则这一点完全可以用约翰与玛丽各自的高度性质、再加上如下事实（并非 BFO 意义上的额外实体）来解释：这两个高度各自实例化某个既定属性的高度共相，而这类共相的总体形成某个线性序。（若玛丽是人，那么类似地，也不需要任何额外实体——例如不需要实例化关系的一个实例——来使这一点为真。）
可实现实体
**阐明**：说 b 是可实现实体，就是说 b 是这样一个特定依存连续体：它寓于某个并非空间区域的独立连续体，并且属于这样一种类型——该类型的实例是在相关联类型的过程中被实现的。[058-002]
**示例**：身为医生的角色、这个边界划定犹他州与科罗拉多州交界处的角色、你的生殖器官的功能、你的血液凝固的倾向、这块金属导电的倾向。
与上述例子分别相关联的过程类型的例子是：诊断、授精、血栓的形成、电流的传输。
实现关系
**阐明**：说 b 在 t 时 realizes c，就是断言：
存在某个物质实体 d
& b 是一个在 t 时以 d 为参与者的过程
& c 是一个 d 在 t 时 bearer_of 的倾向或角色
BFO 2.0 规范与用户指南

===== [原文第 62 页] =====

& b 所实例化的类型与 c 所实例化的类型相关联。[059-003]
**定义域**：过程
**值域**：可实现实体
**定理**：若可实现实体 b 在某个过程 p 中被实现，则 p 与 b 的承载者处于 has_participant 关系之中。[106-002]
**公理**：一切可实现的依存连续体都以并非空间区域的独立连续体作为其承载者。[060-002]
存在上述意义上相互依存的可实现依存连续体（例如丈夫与妻子角色，见 [28, 79] 的描述）。
角色（外部奠基的可实现实体）
**阐明**：b 是角色，意思是：
b 是可实现实体
& b 之所以存在，是因为存在某个单一承载者，它处于某种特殊的物理、社会或制度的境况集合之中，而该承载者并不必然处于这种境况
& b 并非如此：若 b 停止存在，其承载者的物理构造便由此改变。[061-001]
**示例**：神父角色、学生角色、临床试验中受试者的角色、一块石头标记地产边界的角色、一个边界为两个相邻行政区域划界的角色、一座建筑物充当军事目标的角色
"角色"是我们或可称之为外在地实现的——即外部奠基的——可实现实体的另一个名称。一个实体拥有某个角色，并不是由于它自身是怎样的，而是由于某种在外部发生或成立的事情，例如一个学生被一所教育机构录取，一个患者被录入一项临床试验。
BFO 2.0 规范与用户指南

===== [原文第 63 页] =====

角色的可选性
由于角色并不是其承载者内置物理构造的后果，角色是可选的，意思是：角色的承载者可以失去该角色而不因此发生物理改变。若角色停止存在，则承载者并不必随之发生物理改变。角色典型地涉及某种形式的社会性指派或归派。
有些性质与倾向是非可选的，意思是：若它们停止存在，则其承载者也停止存在。（试想质量这一性质。）这类情形将在未来版本的 BFO 中处理。
拥有角色与扮演角色
有时人们会说一个实体扮演角色，例如一名乘客在紧急情况下扮演商用飞机上飞行员的角色，或者一份伪造的无记名债券扮演为一笔贷款提供担保的角色；但这个人与这份债券实际上并不拥有那些角色。BFO 2.0 只给出 has_role 关系。
倾向（内部奠基的可实现实体）
**阐明**：b 是倾向，意思是：
b 是可实现实体
& b 的承载者是某个物质实体
& b 是这样的：若 b 停止存在，则其承载者发生物理改变，
& b 的实现发生于、并且正因为其承载者处于某种特殊的物理境况而发生，
& 这一实现是凭借承载者的物理构造而发生的。[062-002]
**示例**：元素 X 的一个原子具有衰变为元素 Y 原子的倾向，细胞壁倾向于通过胞吞与胞吐运输细胞物质，某些人有结肠癌的易感倾向，儿童天生倾向于以某些方式对对象进行分类。
不存在关系性倾向。因此，每个倾向都恰好是一个承载者的倾向。
BFO 2.0 规范与用户指南

===== [原文第 64 页] =====

与角色不同，倾向不是可选的。若一个实体具有一定的物理结构，则它就具有一定的倾向。若其物理构造发生改变，它便可能失去该倾向。因此，倾向也可以称为内部奠基的可实现实体。也就是说，它是一种反映了它所寓于的物质实体的（内置的或后天获得的）物理构造的可实现实体。
**公理**：若 b 是可实现实体，则对 b 存在的一切时间 t，b 在 t 时 s-depends_on 某个物质实体。[063-002]
倾向沿一条强度连续统而存在，其强弱取决于承载者要实现该倾向所须克服的阈值。较弱的倾向仅在触发案例中的一小部分中得到实现；较强的倾向则在远大得多的比例中得到实现 [89]。
每个倾向类型都与一个或多个特征性实现过程类型相关联——这些类型为那些使相应倾向实例得以实现的过程所实例化。倾向还可以与特征性触发过程类型相关联——这些类型为那些使倾向得以实现的过程（例如，对于我们称为"易碎性"的倾向而言，落到坚硬表面上的过程）所实例化。"因果性"一词常被用来指称这种触发—实现过程对。BFO 尚未纳入因果性理论，尽管可以预期，任何这样的理论都将以这类过程对——连同我们上文对因果统一性诸类型的处理——作为其出发点。
按照 OGMS，疾病是倾向 [27]。当我们考虑特定疾病的遗传因素与其他风险因素时，我们所指的也是倾向。后者是疾病的易感倾向——换句话说，它们是获得某些进一步倾向的倾向（升高的风险）。这种易感倾向的实现在于这样一些过程：它们改变其承载者的物理构造，使该承载者的某些部分继而行该疾病之物质基础的作用。
功能
**阐明**：功能是这样一种倾向：它凭借承载者的物理构造而存在，而承载者之所以拥有这物理构造，是因为它或是通过演化（在自然生物实体的情形下）、或是通过有意设计（在人工物的情形下）而生成为如今的样子，以便实现某种类型的过程。[064-001]
BFO 2.0 规范与用户指南

===== [原文第 65 页] =====

**示例**：唾液中淀粉酶把淀粉分解为糖的功能、锤子敲钉子的功能、心脏起搏器通过电调节心脏搏动的功能
功能在称为功能运作的过程中得到实现。每个功能都有一个具有特定类型物理构造的承载者。在生物学的情形下，这意味着承载者属于这样一个类型：它经由自然演化而承载该功能（如下丘脑分泌激素）。在人工物的情形下，这意味着承载者属于这样一个类型：它是设计的产物（如为盛放液体而设计的锥形瓶），或者（如青霉素的情形）是经有意挑选的。锥形瓶内部的空腔（场所）本身并不拥有功能，而只是从其物质宿主那里继承功能。
一只给定的眼睛具有看的功能，或者一把给定的螺丝刀被设计和制造成具有紧固螺丝的功能，这并不是偶然的或任意的。毋宁说，这些功能对于这些实体是内在的，因为这后者正是为拥有相应的物理构造而演化出来或制造出来的。因此，心脏的功能是泵血，而不仅仅是发出咚咚声。后者是心脏正常运作的副产品。此外，螺丝刀的功能还与螺丝的倾向绑定在一起：两者相互依存（这是相互类属依存的一个例子——见下文——因为螺丝刀的功能可以借助许多不同的螺丝来实现）。
与其他种类的倾向一样，功能是内部奠基的可实现实体：它是这样的——若它停止存在，则其承载者发生物理改变。在有些情形中，一个实体即使发生了物理改变、以至于无法行使功能，也仍然保有其功能。一个肺或阁楼风扇处于无法运作的状态，表明这些东西的物理构造发生了改变——肺的情形也许是因为癌变病灶；阁楼风扇的情形是因为缺了一颗螺丝。但这些实体此时仍然拥有其功能；只是在物理缺陷被消除（例如通过临床干预或机械修理）之前，它们无法行使这些功能。只有当这些实体被剧烈地改变时——例如肺的情形，通过宿主生物体的死亡——它们才会失去其功能 [90]。
过去，我们区分出两个功能变种：人工物功能与生物功能。然而它们并不是 BFO:function 的被断言子类型，因为同一功能——例如泵送、运输——既可以存在于人工物中，也可以存在于生物实体中。为产生一个独立的单一层次结构所需的被断言功能子类型
BFO 2.0 规范与用户指南

===== [原文第 66 页] =====

并不是人工物功能、生物功能等，而是运输功能、泵送功能等。
被定义的关系
**定义**：a 在 t 时 role_of b =定义 a 是角色且 a 在 t 时 inheres_in b。[065-001]
**定义**：a 在 t 时 disposition_of b =定义 a 是倾向且 a 在 t 时 inheres_in b。[066-001]
**定义**：a 在 t 时 function_of b =定义 a 是功能且 a 在 t 时 inheres_in b。[067-001]
**定义**：a 在 t 时 has_role b =定义 b 在 t 时 role_of a。[068-001]
**定义**：a 在 t 时 has_disposition b =定义 b 在 t 时 disposition_of a。[069-001]
**定义**：a 在 t 时 has_function b =定义 b 在 t 时 function_of a。[070-001]
物质基础
我们把倾向（从而也把功能）引入 BFO，是为了提供一种手段，用来指称我们可以视为世上事物的潜能或力量者，而无须对假想的"可能世界"或"可能对象"进行量化。每当一个倾向存在时，它都是某一事物的倾向，即其物质承载者的倾向。倾向在每一种情形下的存在，都是因为存在着某一相应的、就其本性而言是非倾向性的实在部分，我们称之为该倾向的物质基础。相关的关系可以阐明如下：
**阐明**：b 在 t 时 has_material_basis c 的意思是：
b 是倾向
& c 是物质实体
& 存在某个 d 在 t 时 bearer_of b
& c 在 t 时 continuant_part_of d
& d 在 t 时 has_disposition b，是因为 c 在 t 时 continuant_part_of d。[071-002]
BFO 2.0 规范与用户指南
===== [原文第 67 页] =====

**示例**：约翰的轮胎磨损不均这一倾向的物质基础，是他汽车那磨损的悬挂系统；约翰当前咳嗽倾向的物质基础包括：他上呼吸道的病毒感染；他喉咙中能检测异常感觉的神经元；大脑中启动咳嗽反应的神经元；移动横膈膜的运动神经元；横膈膜本身（的某个部分）；以及约翰的肺（的某个部分）。
在有些情形中，物质基础与某个性质相关联。于是，若一部分玻璃是透明的，则这一透明性的物质基础就是这部分玻璃本身。但还可以说更多，即：这一透明性之所以成立，是因为这部分玻璃中的分子目前以某种方式组织着，因此该分子聚合体具有一个性质：晶格结构。
3.8 类属依存连续体
**阐明**：b 在 t₁ 时 g-depends on c 的意思是：b 在 t₁ 时存在且 c 在 t₁ 时存在 & 对某个类型 B 成立：(c 在 t₁ 时实例化 B) & 必然地，对所有 t（若 b 在 t 时存在，则存在某个 C 的 instance_of 在 t 时存在）& 并非（b 在 t₁ 时 s-depends_on c）。[072-003]
**定义域**：类属依存连续体
**值域**：独立连续体
**公理**：若 b 在某时 t g-depends_on c，则 b 在其存在的一切时间都 g-depends_on 某物。[073-001]
**定义**：b 是类属依存连续体 =定义 b 是 g-depends_on 一个或多个其他实体的连续体。[074-001]
**示例**：你笔记本电脑上的 pdf 文件、我笔记本电脑上作为其副本的那个 pdf 文件；这个蛋白质分子的序列；那个蛋白质分子中作为其副本的序列。
如前所见，BFO 的特定依存连续体受不可迁移公理约束——它们不能从一个承载者迁移到另一个承载者。与之对照，类属依存连续体在某种意义上可以迁移，即通过一个精确复制的过程，这使得例如同一个信息人工物能够被保存到多个存储设备上。
BFO 2.0 规范与用户指南

===== [原文第 68 页] =====

我们可以直观地把类属依存连续体设想为复杂的连续体模式（复杂性质），即由作者或设计师创造的那类模式，或者（在 DNA 序列的情形下）由演化过程造成的模式。类属依存连续体的进一步例子包括：棋盘模式、可口可乐标识、交通标志的图案。每个这样的模式仅在它被具体化为某个相应的特定依存连续体时才存在——我面前这个木制棋盘上黑白方格的图案；这个可口可乐瓶标签上红白漩涡的图案；这块交通标志牌上油漆的图案。
这样的模式可以高度复杂。某一特定的（由字母表字母及相伴标点与间距构成的）模式——它是一部文学作品——具体化为这部作品这一份与那一份特定复制本中的墨迹模式。当你创作一部小说时，你首先在你的手稿上创造出一个特定依存的墨迹模式，这个模式仅在墨迹以某种方式铺展时才存在。此外，你还创造出类属依存连续体类型"小说"的一个特定实例。当你继而以图书形式印制更多复制本时，你就创造出独立连续体类型"图书"的多个特定实例。
具体化关系
**阐明**：b 在 t 时 concretizes c 的意思是：
b 是特定依存连续体
& c 是类属依存连续体
& 对某个并非空间区域的独立连续体 d，
b 在 t 时 s-depends_on d
& c 在 t 时 g-depends on d
& 若 c 从承载者 d 迁移到另一个承载者 e，则会在 e 中产生 b 的一个副本。[075-002]
**定义域**：特定依存连续体
**值域**：类属依存连续体
你的数据库中的条目是以你硬盘中的性质实例的形式被实例化的模式。数据库本身是这些模式的一个聚合体。当你创建该数据库时，你就创造了
BFO 2.0 规范与用户指南

===== [原文第 69 页] =====

类属依存连续体类型"数据库"的一个特定实例。数据库中的每个条目都是类属依存连续体类型 IAO:information content entity（信息内容实体）的一个实例。
类属依存连续体可以多种方式被具体化：你可以把一首诗具体化为你头脑中记忆痕迹的模式；你可以通过把一个软件安装进你的计算机来具体化它；你可以把你在烹调书中找到的一份食谱具体化——把它转变为一个作为可实现依存连续体存在于你头脑中的计划。
**公理**：若 b 在某时 t g-depends on c，则存在某个 d，使得 d 在 t 时 concretizes b 且 d 在 t 时 s-depends_on c。[076-001]
音乐作品与实验方案
在贝多芬第九交响曲这样的音乐作品的情形中，存在某个抽象的模式，一个类属依存连续体，我们称之为 #9。#9 是"交响曲"这一类型的实例，而后者本身又是"音乐作品"类型的一个子类型。#9 被具体化为某些特定的依存连续体墨迹模式——我们在乐谱的印刷本中见到的那些——或者（例如）被具体化为黑胶唱片纹道的那种特定依存连续体模式。乐谱是类属依存连续体类型"计划规范"（plan specification）的一个实例，它规定如何创建一场相应的音乐演出。这一计划规范以分布式的方式被具体化，形式为一个分布在指挥与乐团各成员头脑中的子计划网络，它们共同构成一个创作 #9 之音乐演出的计划。当指挥与乐团协同工作、创造出某种符合乐谱并可经由听众听觉神经的相应激发模式而被其听到的空气振动模式时，这个复杂的可实现依存连续体便得到实现。
上述内容的一个后果是：我们实际上无法聆听贝多芬第九交响曲本身，而只能聆听其演出。
类似地，当一个研究团队决定按照一份已发表的方案来做一个实验时，该方案本身是"计划规范"类型的一个类属依存连续体实例。团队负责人在她头脑中把该方案具体化，从而创造出那个作为她执行此实验之计划的可实现特定依存连续体。与此同时，她创建一系列子方案，即为她团队各个成员分别制定的计划规范。后者的每一个继而在相应团队成员的头脑中被具体化为一个在该实验中执行相应
BFO 2.0 规范与用户指南

===== [原文第 70 页] =====

子活动的计划。实验本身是这些计划的总体实现，其产出如出版物、数据库等，如生物医学调查本体（OBI）所描述。
3.9 发生体
**阐明**：发生体是在时间中展开自身的实体，或者是此类实体的瞬时边界（例如开始或结束），或者是此类实体 occupies_temporal_region 或 occupies_spatiotemporal_region 的一个时间区域或时空区域。[077-002]
发生体领域中的自然单元比独立连续体领域中的要少。因此，在这里找不到"对象"的对应物。在 BFO 1.0 中，"过程"充当这样的对应物。在 BFO 2.0 中，"过程"毋宁说是"物质实体"在发生体一侧的对应物。发生体领域中确实存在的那些自然单元——与经设计的、被有意执行的单元相对照——典型地或者寄生于连续体一侧自然单元的存在，或者其本性是约定性的。因此，我们可以数生命；可以数足球比赛；可以数在实验中或在化工制造中进行的化学反应。我们却无法数比如在一次昆虫交配行为插曲中进行着的那些过程。
即使在自然单元可辨认的地方，例如在心脏搏动这样的循环过程中的一个个循环，相关过程也形成一个没有间断的序列。因此，这里不存在与比如分隔台球或行星的空间间隙相类似的时间间隙。生物体的生命是过程单元，但它们同样得自连续的一系列前生命过程，并又展开为连续的一系列后生命过程。过程的边界的清晰例子几乎总是约定那一类的（午夜、手术室里或死亡证明上宣告的死亡时刻、战争状态的开启）。
发生体是过程，或过程的边界，或时间区域或时空区域。过程可以被任意地求和与切分。特别地，我们可以识别子过程——时间部分——它们是占据着整个过程所占据时间区间的各组成时间区间的约定区段。时间部分关系
BFO 2.0 规范与用户指南

===== [原文第 71 页] =====

我们在上文引入了 occurrent_part_of 关系。现在我们可以以它为基础识别其子关系 temporal_part_of，它成立于两个发生体之间当前者是后者的一个相位或子过程（一个切片或区段）时：
[图：图 1：过程的时间部分，图见原文档]
**定义**：b temporal_part_of c =定义
b occurrent_part_of c &
& 对某个时间区域 t，b occupies_temporal_region t
& 对所有发生体 d、t′（若 d occupies_temporal_region t′ 且 t′ occurrent_part_of t，则（d occurrent_part_of b 当且仅当 d occurrent_part_of c））。[078-003]
因此，b 恰好是 c 在 t 上的限制。一位足球运动员心脏的一次搏动，是一场足球比赛的发生体部分，但不是其 temporal_part。
**示例**：今天下午 4 点到 5 点你的心脏的搏动，是你的心脏搏动过程的一个时间部分；你生命的第 4 年是你的生命的一个时间部分。一场足球比赛的第一节是该场比赛整体的一个时间部分。今天下午 4 点到 5 点你的心脏的搏动过程，是你的心脏搏动的整个过程的一个时间部分。你生命的第 4 年是你的生命的一个时间部分，分隔你生命第 3 年与第 4 年的那个过程边界同样如此。
**定义**：b proper_temporal_part_of c =定义 b temporal_part_of c 且并非（b = c）。[116-001]
BFO 2.0 规范与用户指南

===== [原文第 72 页] =====

**定理**：若 b proper_temporal_part_of c，则存在某个 d，它 proper_temporal_part_of c 且与 b 没有共同部分。[117-002]
核查：[117-002] 可作为定理由上述定义与部分学诸公理证明。
时间部分常被称为一个发生体的阶段或相位。
**公理**：b 是发生体实体，当且仅当 b 是拥有时间部分的实体。[079-001]
既然时间区域是自身的时间部分（尽管不是自身的真时间部分），这就特别意味着：零维时间区域（时间点）也是发生体。
发生体的子类型如下：
过程
过程轮廓（实验性）
历史
过程边界
时间区域
零维时间区域
一维时间区域
时空区域
投影关系
**阐明**：说每个时空区域 s temporally_projects_onto 某个时间区域 t，就是说 t 是 s 的时间延展。[080-003]
**阐明**：说时空区域 s 在 t 时 spatially_projects_onto 空间区域 r，就是说 r 是 s 在 t 时的空间广度。[081-003]
BFO 2.0 规范与用户指南

===== [原文第 73 页] =====

每个时空区域都投影到某个时间区域之上，并且在其广度内的每个时间点投影到某个空间区域之上（这一切都相对于某个参照系而言）。
occupies 与 occurs_in 关系
**阐明**：p occupies_spatiotemporal_region s。这是发生体 p 与作为其时空广度的时空区域 s 之间的一个初始关系。[082-003]
**定义域**：发生体
**值域**：时空区域
**阐明**：p occupies_temporal_region t。这是发生体 p 与这样一个时间区域 t 之间的初始关系：p 所 occupies_spatiotemporal_region 的那个时空区域投影到 t 之上。[132-001]
**定义域**：发生体
**值域**：时间区域
**公理**：每个时间区域都 occupies_temporal_region 自身。[137-001]
occupies_spatiotemporal_region 与 occupies_temporal_region 关系是 occupies_spatial_region 关系在发生体一侧的对应物。
**定义**：b occurs_in c，当且仅当 b 是过程且 c 是物质实体或非物质实体 & 存在时空区域 r 且 b occupies_spatiotemporal_region r & 对所有 t，若 b exists_at t，则 c exists_at t & 存在空间区域 s 与 s′，其中
BFO 2.0 规范与用户指南

===== [原文第 74 页] =====

b 在 t 时 spatially_projects_onto s
& c 在 t 时 occupies_spatial_region s′
& s 在 t 时 proper_continuant_part_of s′ [143-001]
3.10 过程
过程
**定义**：p 是过程 =定义 p 是拥有真时间部分的发生体，且对某个时间 t，p 在 t 时 s-depends_on 某个物质实体。[083-003]
**示例**：一个生物体的生命、一个睡眠过程、一个细胞分裂过程、一次心脏搏动、一个减数分裂过程、一个疾病的病程、一只鸟的飞行、你的衰老过程。
历史是过程的一个重要子类型。
正如存在关系性质一样，也存在关系过程，后者以多个物质实体为其 s-depends_on 的相对项。
关系过程的例子：约翰看见玛丽 [1, 4]、一个运动物体撞上墙壁、一场斯诺克比赛、对一次爆炸的录像。
历史
**阐明**：历史是这样一种过程：它是在一个物质实体或场所所占据的时空区域中发生的过程总体的和，包括该实体表面上的、或它作为宿主的那些空腔之内的过程。[138-001]
（参见 OGMS 对"扩展生物体"的定义，以及 [13] 中对胚胎学的处理。）按上述说法，一个物质实体的历史将包括中微子穿过时在其内部的运动。在 OGMS 中（核查），我们把一个生物体的生命历程定义为以该生物体作为参与者的所有过程为其部分的过程。
BFO 2.0 规范与用户指南
===== [原文第 75 页] =====

物质实体与其历史之间的关系是一一对应的。因此，历史是非常特殊的一类过程：不仅对任何物质实体 a 而言，恰好存在一个是 a 的历史的过程；而且对每个历史而言，也恰好存在它是其历史的那个物质实体。
**阐明**：b history_of c：若 c 是物质实体或场所，且 b 是作为 c 之唯一历史的那个历史。
**公理**：若 b history_of c 且 b history_of d，则 c = d [XXX-001]
**定义域**：历史 [XXX-001]
**值域**：物质实体或场所 [XXX-001]
**定义**：b has_history c，当且仅当 c history_of b [XXX-001]
历史是可加的。因此，对任何两个物质实体 b 与 c，b 与 c 之和的历史就是它们各自历史之和。
过程边界
**定义**：p 是过程边界 =定义 p 是过程的一个时间部分 & p 没有真时间部分。[084-001]
**公理**：每个过程边界都 occupies_temporal_region 一个零维时间区域。[085-002]
**示例**：你生命第 2 年与第 3 年之间的边界。
参与关系
**阐明**：has_participant 是过程、连续体、以及该连续体以某种方式参与该过程的时间区域这三者之间的一个实例层关系。[086-003]
**定义域**：过程
**值域**：并非空间区域的独立连续体、特定依存连续体、类属依存连续体
BFO 2.0 规范与用户指南

===== [原文第 76 页] =====

**公理**：若 b 在 t 时 has_participant c，则 b 是发生体。[087-001]
**公理**：若 b 在 t 时 has_participant c，则 c 是连续体。[088-001]
**公理**：若 b 在 t 时 has_participant c，则 c 在 t 时存在。[089-001]
**公理**：若 b 在 t 时 has_participant c 且 c 是特定依存连续体，则存在某个并非空间区域的独立连续体 d，c 在 t 时 s-depends_on d 且 b 在 t 时 s-depends_on d。[090-003]
**公理**：若 b 在 t 时 has_participant c 且 c 是类属依存连续体，则存在某个并非空间区域的独立连续体 d，使得 c 在 t 时 g-depends on d 且 b 在 t 时 s-depends_on d。[091-003]
因此，特定依存实体与类属依存实体都参与过程——例如当一个文件从一个硬盘被复制到另一个硬盘时——但只能经由其特定依存具体化的承载者而参与。
空间区域不参与过程。
关于性质在过程中的参与，见下文对性质变化的处理。
3.11 作为特定依存实体的性质与过程
本体论方形
BFO 推广了 Zemach 的连续体实体观念：它允许作为连续体的不仅有事物（如铅笔与人），还有依存于事物的实体，如性质、角色与倾向。因此，BFO 不仅借鉴了亚里士多德（Aristotle）对共相与殊相的区分，还借鉴了他对实体（substances）与偶性（accidents）的划分——这一划分在 BFO 中再现为独立连续体与依存连续体的对立。
可定属性与既定属性性质共相
BFO 2.0 规范与用户指南

===== [原文第 77 页] =====

在 BFO 中，性质是独立自存的实体（即文献中别处称为殊型或个体偶性的那一类）。它们是依存于作为其承载者的独立连续体实体（如行星、生物体、分子）的实体。
性质实例化性质共相，后者分为可定属性（如温度、长度与质量）与既定属性（如 37.0°C 的温度、1.6 米的长度、4 kg 的质量）。（预先提示本文档后文对"过程轮廓共相"的讨论：我们可以把既定属性性质共相称为性质轮廓。）[84]
可定属性性质共相是刚性的，意思是：若一个可定属性性质共相在某个承载者存在期间的任一时刻被该承载者例示，则它在每一这样的时刻都被例示。约翰的温度——某个从约翰存在之始到终都寓于约翰的性质实例——从约翰存在之始到终都实例化同一个可定属性共相"温度"。与之对照，既定属性性质共相是非刚性的：同一个性质实例可以在不同时刻实例化不同的既定属性共相，如图 8 所示。可定属性与既定属性之间的这一平行区分也适用于可实现实体。
[图：图 8：约翰的温度及其在不同时刻所实例化的一些可定属性与既定属性共相，图见原文档]
我们顺带指出，既定属性温度共相独立于任何用来描述它们的单位制。这里以摄氏度来指称的这些共相，甚至在一个从未建立过温度测量单位制的世界中也会被实例化。
BFO 2.0 规范与用户指南

===== [原文第 78 页] =====

当临床医生比如说约翰的体温处于某个"正常"范围之内时，他们所指的是寓于约翰的既定属性性质，但他们是在与同一参照人群中寓于其他人的相应性质的平均值的关系中来描述它们的。一个人仅在相对于某个更大人群（在该人群中的人）的（温度性质）时，才拥有正常体温（例如在室内环境中静卧的健康人、正在从肺炎中恢复的人，等等）。
我们这里的首要关注点是 BFO 对发生体的处理，后者包括过程、过程边界（例如开始与结束）、以及过程与过程边界所占据的时间区间与时间点。由于过程在时间中延展，这意味着：对每个过程，我们都可以识别出任意多的子过程，它们占据整个过程所占据时间区间的各个子区间。
断言一个实体是另一个实体的发生体部分，意思不过是：两者都是发生体，且前者是后者的一个部分。在你的生命历程中发生在你上躯干内的过程之和，是在同一时间区间内发生在你全身的所有过程之和的一个真连续体部分。然而，当前者恰好是后者到某个作为后者所占据时间区域之真部分的时间区域的限制时，两个发生体之间还成立着一个更窄的关系。一个实体作为另一个实体的时间部分是怎么一回事，已在上面定义。
过程测量数据问题
严格说来，过程测量、测量过程与测量数据并不属于 BFO 这类形式本体的权限范围。然而，探索当 BFO 被用来注释性质测量的结果时会发生什么，是有价值的。在一个典型情形中，例如测量你的身高时，可以区分出下列要素：
(1) 作为你的这个 BFO:object，
(2) 作为你的身高的这个 BFO:quality，
BFO 2.0 规范与用户指南

===== [原文第 79 页] =====

(3) 当我们测量你的身高时所测得的、从你头顶到脚底的那个 BFO:two-dimensional spatial region（二维空间区域），
这一测量的结果通过下列要素来指称：
(4) IAO:scalar measurement datum（标量测量数据项）："1.7 m 高"。
上述清单中的每一项都可以毫无疑义地识别为实例化某个 BFO 范畴。(4) 是一个数据项，例如你笔记本电脑上某个文件中的一条记录。该数据项被称为"类属依存"于其承载者，因为它可以通过一个精确复制的过程被转移到另一台笔记本电脑。与之对照，你笔记本电脑的温度特定依存于该笔记本电脑，因为一个物质实体的温度（温度殊型，即"温度"这个共相的这一特定实例）不能迁移到另一个物质实体。
当人们尝试用 BFO 术语对过程测量的结果作相应的分析时，出现了一个问题。例如，在一个以恒定速度运动的物体的情形中，我们在这里至少可以区分出下列要素：
(1) 运动着的这个 BFO:object，
(2) 运动的这个 BFO:process，
(3) 该过程所占据的 BFO:temporal region（时间区域），
(4) 该过程所占据的 BFO:spatiotemporal region（时空区域）（运动的路径），
(5) 该过程在某个时间点 t 的速度，
其中 (5) 通过下列要素来指称：
(6) IAO:scalar measurement datum（标量测量数据项）："3.12 米每秒"。
(1)–(4) 与 (6) 中的每一项都实例化一个易于识别的 BFO 范畴。另一方面，第 (5) 项带来了一个问题，因为显而易见的候选范畴——过程性质，即连续体一侧的 BFO:quality 在发生体一侧的对应物——并不被 BFO 承认。要明白为什么不承认，
BFO 2.0 规范与用户指南

===== [原文第 80 页] =====

请考虑下面这个场景，它旨在说明 BFO 所设想的、支配连续体领域与发生体领域的彼此对照的逻辑—本体论秩序。[14]
过程为何不变化
首先想象约翰，一个 BFO:object，在某月的第一天要么开始、要么不开始为期一个月的节食。在前一情形，约翰的可定属性重量性质将下降；在后一情形，该性质将保持恒定。无论哪种情形，到月底时，约翰仍将与该月第一天时是同一个对象。约翰及其重量都是第一类实体，从而实例化了在相应的 BFO 一致性本体中得到表示的共相（"人"与"重量"）。
与之对照，在一个过程——例如约翰的生命——的情形中，无法想象任何平行的场景。我们当然可以把约翰的生命设想为在两个不同场景下有所不同——有节食的生命；无节食的生命。但这样一来，无论从一个想象的生命到另一个想象的生命的变化多么小，我们在这里想象的都是两个不同的生命。
正如 Galton 与 Mizoguchi 所指出的 [53]，文献中已有人提出有说服力的论证，大意是：过程不能变化，因为过程就是变化（它们是作为其参与者的那些连续体实体中的变化）。诚然，我们有一些说话方式，其表面语法暗示过程能够变化。但当我们比如说"让我们加速这个过程"时，我们的意思是：让我们确保某个正在发生的过程，是一个若我们不付出某种特定的额外努力便会发生的那个过程更快的过程。
由于独立连续体会随时间获得和失去部分，连续体一侧的实例层部分关系是带时间索引的。与之对照，发生体一侧的实例层部分关系总是以不带索引的方式成立。诚然，一个过程可以拥有作为其相继时间部分的、在多方面各不相同的子过程。但在这里发生变化的是过程中的参与者——而这些参与者无一例外是连续体。
有些连续体共相，如"幼虫"或"胎儿"，是非刚性的，意思是：若某个生物体 b 在 t 时实例化共相"幼虫"，则并不能得出 b 在其存在的一切时间都实例化"幼虫"，因为"幼虫"是一个非刚性共相。与之对照，发生体一侧的共相总是刚性的，因此若一个发生体在某时实例化某个共相，则它在一切
BFO 2.0 规范与用户指南

===== [原文第 81 页] =====

时间都实例化该共相。[16] 这是因为，虽然连续体可以随时间从一个类型变为另一个类型（如胚胎变为胎儿、胎儿又变为婴儿 [13]），在发生体一侧却无法辨认出任何类似种类的变化。
过程测量数据问题之解的第一近似
这个问题本来恰当地落在 IAO 的覆盖领域之内。然而它需要在此处理，因为它触及 BFO 框架一个表面上的短板的核心。
一个奔跑过程可以被描述为在某段时间区间内连续加速。但同样地，更确切地说，是那个运动着的物体在变化，而不是该物体所参与的那个过程。当然，我们可以这样说话，仿佛给定一个比如说以速度 v 进行的奔跑，就在该奔跑本身之外还存在该过程的某个属性——即它是加速过程的属性。而如果 BFO 要为科学家提供用于注释测量信息的公共词汇表的基础，那么 BFO 当然必须提供某种简单的手段，来在发生体一侧注释这类述谓，正如它在连续体一侧提供了注释对象的测量及其他性质的手段一样。但我们的论点是：对发生体而言，这类述谓只是一种说话方式：并不存在在奔跑过程本身之外、使它们为真的额外第一类实体。那么，我们该如何回应用 BFO 的用户对注释来自测量及其他以过程为目标的述谓所得数据的需求？
我们的回答，作为第一近似，非常简单：当我们比如说把"速度为 3.12 m/s"述谓于某个运动过程时，我们并不是在断言该过程拥有某个特殊的性质（同一个过程在另一场景下可能不具有该性质）；我们是在断言该过程属于某个特殊的类型。于是，一个大意如下的断言：
(1) 运动 p 在 t 时具有速度 v
与其说类似于：
(2) 兔子 r 在 t 时具有重量 w，
BFO 2.0 规范与用户指南

===== [原文第 82 页] =====

不如说类似于：
(3) 兔子 r 在 t 时 instance_of 共相"兔子"。
换句话说，(1) 应被解释为具有如下形式：
(4) 运动 p 在 t 时 instance_of 共相"t 时速度为 v 的运动"。
注意，这并不意味着一个过程可以从此刻到下一刻改变其类型（正如一只兔子不能改变其物种那样）。毋宁说，当一个过程在 t 时是以速度 v 运动的过程、而在 t+ 时是以速度 v+ 运动的过程时，这是因为该过程在 t 前后存在的部分所实例化的类型，不同于它在 t+ 前后存在的部分所实例化的类型。
还请注意，上述以实例化关系处理述谓的做法，体现了整个 BFO 本体中的一贯方针——这是维持 BFO 本体论简单性之策略的一部分。在 BFO 中，不存在发生体的性质，正如不存在性质的性质，也不存在空间区域或时间区域的性质。撇开独立连续体的性质这一唯一情形不谈，BFO 中的述谓一般都借助实例化关系来处理，如表 1 所示：
| BFO 中的述谓 | 以实例化关系作出的处理 |
|---|---|
| 空间区域 r 具有体积 w | r instance_of 共相"具有体积 w 的空间区域" |
| 体积性质 q 具有值 2 立方米 | q 的承载者在 t 时精确定位于空间区域 r，且 r instance_of 共相"1 立方米空间区域" |
| 时间区域 t 具有时长 d | t instance_of 共相"具有时长 d 的时间区域" |
| 过程 p 具有时长 d | 过程 p occupies_temporal_region 时间区域 t，且 t instance_of 共相"具有时长 d 的时间区域" |
| 温度性质 q 具有值 63 摄氏度 | q instance_of 共相"63 摄氏度温度性质" |
**表 1：BFO 中述谓的示例**
BFO 2.0 规范与用户指南
===== [原文第 83 页] =====

3.12 作为依存实体的过程
过程本身与其作为参与者的独立连续体之间的关系，正如性质与其作为承载者的独立连续体之间的关系一样。我们的策略是：以过程实例与过程共相之间的实例化关系为基础，来说明过程述谓（真的过程述谓谈论）如何关联于底层实在。然而，要使这样一条路线行得通，我们需要找到一种办法来公正对待如下事实：实验者所要对付的过程典型地高度复杂。例如，一个奔跑过程可能同时使如下断言为真：它不仅是下列可定属性共相的实例：
- 奔跑过程
- 恒速奔跑过程
- 心血管锻炼过程
- 排气过程
- 压力袜测试过程
而且也是诸如下列量化上既定的共相的实例：
- 时长 30 分钟的奔跑过程
- 3.12 m/s 的运动过程
- 每分钟消耗 9.2 卡路里的能量燃烧过程
- 每公里利用 30.12 升氧气的用氧过程
等等。
过程涉及变化这一点，于是反映为上述清单中的某些共相可以非刚性地成立；因此，约翰的奔跑过程可能在某一时刻是每分钟消耗 9.2 卡路里的能量燃烧过程，而在另一时刻是每分钟消耗 8.7 卡路里的能量燃烧过程。
图 9 展示了人的心脏单次搏动中发生在左心室内的心脏事件。该图告诉我们，心脏的每一次相继搏动都（至少）涉及六种不同的
BFO 2.0 规范与用户指南

===== [原文第 84 页] =====

生理过程，分别对应于沿主动脉压、心房压、心室压、心室容积、电活动与电压这六个不同维度的测量。（这里电压被用作声音强度的替代指标。）（正如 de Bono 等人指出的，这些测量反映了科学家用常微分方程创建的人类生理学模型中所编码的变量 [85]。）
[图：图 9：一幅 Wiggers 图，显示发生在左心室内的心脏事件（http://en.wikipedia.org/wiki/Cardiac_cycle）。图见原文档]
该图说明：当测量一个复杂系统（如人体）中的活动时，我们的测量过程及由此产生的测量数据所关联的，仅仅是对应整个过程沿特定结构维度的变化。在奔跑的例子中，这些不同的
BFO 2.0 规范与用户指南

===== [原文第 85 页] =====

测量过程所指向的是整个过程内部与运动速度、消耗的能量、利用的氧气等相关的结构维度。在每种情形中，我们都聚焦于一个结构维度，并在一个选择性抽象的过程中忽略或剥离掉整个过程内部的所有其他维度。
在测量过程时，选择性抽象在最简单的情形下产生出性质序列的表示。这种性质序列就是我们下文将称为过程轮廓者的一个简单例子。例如，当我们测量患者约翰的体温上升过程时，约翰本人就是我们在约翰的体温图上所测量并记录的那些温度性质的承载者。而当我们通过按固定间隔测量约翰的身高与体重来测量约翰的生长过程时，同样也是约翰在充当我们所测量并记录的那些性质的承载者。这种简单类型的过程轮廓可以用一幅图来表示，其中把某种性质的度量值对时间绘出。
性质及其部分之间的相互依存
在我们测量连续体时，也有类似的选择性抽象过程，它——同样在最简单的情形下——产生性质的表示（身高、质量等的性质）。在颜色性质的领域，我们可以区分出三个变化维度，对应于色相、亮度与饱和度这三个可以独立测量的、相互特定依存的部分。一个色相实例就其本性而言，不能脱离某个亮度与饱和度实例而存在；类似地，亮度与饱和度的实例也不能脱离某个特定的色相实例而存在 [45]。这产生出图 10 所描绘的那种依存结构。[3, 20]
BFO 2.0 规范与用户指南

===== [原文第 86 页] =====

[图：图 10：一个颜色实例的三个实例层部分（a、b、c）之间的三边相互依存：色相（）、亮度（）与饱和度（）。（译注：原文括号内的符号在文本提取中丢失）图见原文档]
该图所表示的部分，同样可以被观察者通过一个选择性注意的过程分离出来——例如当我们测量一个颜色样本的饱和度而忽略其色相与亮度时——但它们只能存在于给定种类的某个整体之中。
3.13 过程轮廓（实验性）
我们可以在过程及其部分之间辨认出多种不同种类的依存关系。例如，当一把钥匙被用来开一把锁时，钥匙与锁的运动构成一个相互依存的过程对；当一对拳击手在拳台上对练时，或当一对伦巴舞伴一同舞过舞池时，也存在类似情形。
对许多过程族群——例如人体新陈代谢或生理学的过程族群——研究者已经辨认出复杂的储备库，包含我们此后将称为过程轮廓共相的共相。临床医生以时间序列图（医疗图表）的形式报告过程测量——例如体温、呼吸或脉搏率——时所作的许多断言，表示的正是这类共相的实例。（详见生命体征本体（Vital Sign Ontology）[91]。）
BFO 2.0 规范与用户指南

===== [原文第 87 页] =====

我们首先引入一个过程与另一个环绕过程之间的关系 process_profile_of，作为发生体部分关系的一种特殊类型，我们将其阐明如下：
**阐明**：b process_profile_of c 成立于：
b proper_occurrent_part_of c
& 存在 c 的某个 proper_occurrent_part d，它与 b 没有共同部分
& 与 b 相互依存
& 且 b、c 与 d 占据同一时间区域 [094-005]
现在我们可以定义过程轮廓如下：
**定义**：b 是 process_profile =定义 b 是过程，且存在某个过程 c，使得 b process_profile_of c [093-002]
过程部分之间这类相互依存的一个特殊子类型，出现在如图 9 所示的那类情形中，其中相关的过程轮廓部分属于充当测量过程之目标的那一类。用 BFO 术语为许多过程测量数据作注释的关键，在于识别相关领域中所制作的相应测量图所表示的过程轮廓。
当约翰在锻炼、同时又在参与一个压力袜测试过程时，约翰执行该测试的过程轮廓与约翰锻炼的过程轮廓相互依存。当对封闭容器中的一定体积气体加热时，气体的压强将上升；当我们测量气体的温度上升或压强上升时，我们在两种情形中都依赖于选择性抽象，它使我们能够识别并测量单一整体过程的两个不同的过程轮廓部分。这里涉及的过程轮廓是：气压的上升与气温的上升。
图 9 应被解释为表示一组相互依存的过程部分，正如图 10 表示相互依存的性质部分一样。
BFO 2.0 规范与用户指南

===== [原文第 88 页] =====

性质过程轮廓
最简单类型的过程轮廓是我们将称为"性质过程轮廓"的那类，它们是这样一些过程轮廓：充当对单个性质的变化进行测量时所涉及的那类选择性抽象的焦点，例如质量、温度、主动脉压等的过程轮廓。
速率过程轮廓
在稍高一点的复杂度层次上，是我们将称为"速率过程轮廓"的那类，它们是选择性抽象的目标，而该抽象所聚焦的不是对时间绘出的既定属性性质的量值，而是这些量值与流逝时间之间的某些比率。例如，一个速度过程轮廓由一幅把单位时间所行距离的比率对时间绘出的图表示。既然速率可以变化，而这类变化本身又可以有变化率，我们在这里就必须处理处在相继层次上的一个过程轮廓共相的层次结构，包括：
- 速度轮廓
  - 恒速轮廓
    - 2 mph 恒速轮廓
    - 3 mph 恒速轮廓
  - 增速轮廓
  - 加速度轮廓
    - 恒加速度轮廓
      - 32 ft/s² 加速度轮廓
      - 33 ft/s² 加速度轮廓
    - 变加速度轮廓
    - 增加速度轮廓
等等。
显然，这里列出的类型与子类型，类似于上文已经讨论过的、BFO 一致性本体在连续体一侧所承认的性质的可定属性与既定属性（原文作 determinable，疑为 determinate 之笔误——译注）类型与子类型。这里同样要请读者记住：在这两组例子中，所涉及的既定属性共相
BFO 2.0 规范与用户指南

===== [原文第 89 页] =====

虽然需要用特定的度量单位来指称，但事实上是独立于单位规定的。
搏动过程轮廓
速率过程轮廓的一个重要子族，由循环过程的搏动或频率轮廓示出，例如约翰心脏每分钟 60 次的搏动过程，或约翰在其摇滚乐队的一次演出中所参与的每分钟 120 次的击鼓过程，等等。
每个这样的过程都包含一个我们将称为搏动过程轮廓实例的部分，它是速率过程轮廓的一个子类型，其中显著的比率不是所行距离，而是单位时间内的搏动循环数。每个搏动过程轮廓实例都实例化可定属性共相"搏动过程轮廓"。但它还实例化在较低一般性层次上的多个更特化的共相，选自：
- 速率过程轮廓
  - 搏动过程轮廓
    - 规则搏动过程轮廓
      - 3 bpm 搏动过程轮廓
      - 4 bpm 搏动过程轮廓
    - 不规则搏动过程轮廓
    - 增速搏动过程轮廓
等等。
在规则搏动过程轮廓的情形中，可以用最简单的方式指定一个速率：用循环数除以该搏动过程轮廓整体所占据时间区域的长度。这类不规则过程轮廓——例如在临床中或飞机仪表盘读数中辨认出的——常常具有诊断意义。
就速率过程轮廓的一般情形而言，测量数据常常不是以跨越某个时间区间被实例化的过程轮廓来表述的，而是以在某个特定时间点成立者来表述的。后者于是按如下方式借前者来定义：
(5) 约翰在时间点 t 以速度 v 运动
BFO 2.0 规范与用户指南

===== [原文第 90 页] =====

其意思，作为第一近似，是断言：存在某个时间区间 (t₁, t₂)——t 在其内部——速度 v 过程轮廓在该区间中被实例化。更精确地（为考虑到约翰可能在 t 附近以连续变化的速度运动这一事实），(5) 必须按大致如下的说法来表述：
(6) 给定无论多小的 ε，我们都能找到某个区间 (t₁, t₂)——t 在其内部——使得约翰运动的速度 w 满足 w 与 v 之差小于 ε。
注意，(5) 中"在时间点 t"的逻辑意义不同于例如下面这句中的意义：
(7) 约翰在时间点 t 具有 64 摄氏度的体温
在 (7) 中，我们把"在 t 时"用作为一个断言的一部分，该断言关乎一个个体对某个连续体共相的实例化；而在 (5) 中，我们用"在 t 时"来挑出过程中实例化某个发生体共相的那个部分——在这里，实例化关系本身（可以说）是无时间性的。
3.14 时空区域
**阐明**：时空区域是作为时空之一部分的发生体实体。[095-001]
"时空"在这里指时空区域这一共相的极大实例。
时空区域是这样的：它们可以 occupied_by 过程。
**示例**：一个人的生命所占据的时空区域、一个癌肿瘤的发展所占据的时空区域、一次细胞减数分裂过程所占据的时空区域。
**公理**：时空区域的一切部分都是时空区域。[096-001]
**公理**：每个时空区域都 projects_onto 某个时间区域。[098-001]
**公理**：每个时空区域在任一时刻 t 都 projects_onto 某个空间区域。[099-001]
投影关系在每种情形中都需要按所采用的参照系来定义。
BFO 2.0 规范与用户指南
===== [原文第 91 页] =====

**公理**：每个时空区域 s 都满足 s occupies_spatiotemporal_region s。[107-002]
**公理**：每个发生体都 occupies_spatiotemporal_region 某个时空区域。[108-001]
**公理**：每个时空区域都 occupies_spatiotemporal_region 自身。
3.15 时间区域
给定一个时间参照系 R，我们可以把"时间 time_R"定义为时间区域这一共相的极大实例。
**阐明**：时间区域是作为相对于某个参照系而定义的时间之一部分的发生体实体。[100-001]
**公理**：每个时间区域 t 都满足 t occupies_temporal_region t。[119-002]
**公理**：时间区域的一切部分都是时间区域。[101-001]
时间区域是发生体可以投影于其上的发生体实体。在 BFO 中引入时间区域，是为时间数据的一致表示提供基础，例如 [68] 所描述的。
零维时间区域
**阐明**：零维时间区域是没有延展的时间区域。[102-001]
**示例**：为一个过程边界所占据的时间区域；此时此刻；工伤事故中一根手指被切断的那一时刻；一个孩子出生的那一刻、死亡的时刻。
**同义词**：时间点。
BFO 2.0 规范与用户指南

===== [原文第 92 页] =====

一维时间区域
**阐明**：一维时间区域是有延展的时间区域。[103-001]
**示例**：一个过程发生于其中的那段时间区域。
一维时间区域　时间区间（temporal interval）是一维时间区域的一个特殊种类，即自连通（没有间隙或断裂）的那一种。
BFO 2.0 规范与用户指南

===== [原文第 93 页] =====

BFO 2.0 规范与用户指南

===== [原文第 94 页] =====

4 参考文献
1. Kevin Mulligan and Barry Smith, "A Relational Theory of the Act", Topoi, 5/2 (1986), 115–130.
2. Barry Smith, "Logic, Form and Matter", Proceedings of the Aristotelian Society, Supplementary Volume 55 (1981), 47–63.
3. Barry Smith and Kevin Mulligan, "Framework for Formal Ontology", Topoi, 3 (1983), 73–85.
4. Barry Smith, "Acta cum fundamentis in re", Dialectica, 38 (1984), 157–178.
5. Barry Smith, "Mereotopology: A Theory of Parts and Boundaries", Data and Knowledge Engineering, 20 (1996), 287–303. Published version
6. Barry Smith, "On Substances, Accidents and Universals: In Defence of a Constituent Ontology", Philosophical Papers, 26 (1997), 105–127.
7. Barry Smith and Achille Varzi, "The Niche", Nous, 33:2 (1999), 198–222.
8. Barry Smith, "Fiat Objects", Topoi, 20: 2 (September 2001), 131–148.
9. Barry Smith and Achille Varzi, "Fiat and Bona Fide Boundaries", Philosophy and Phenomenological Research, 60: 2 (March 2000), 401–420.
10. Barry Smith and Achille Varzi, "Surrounding Space: The Ontology of Organism-Environment Relations", Theory in Biosciences, 121 (2002), 139–162.
11. Barry Smith and Berit Brogaard, "A Unified Theory of Truth and Reference", Logique et Analyse, No. 169-170 (2000, published 2003), 49–93.
12. Barry Smith and David M. Mark, "Do Mountains Exist? Towards an Ontology of Landforms", Environment and Planning B (Planning and Design), 30(3) (2003), 411–427.
13. Barry Smith and Berit Brogaard, "Sixteen Days", The Journal of Medicine and Philosophy, 28 (2003), 45–78.
BFO 2.0 规范与用户指南

===== [原文第 95 页] =====

14. Pierre Grenon and Barry Smith, "SNAP and SPAN: Towards Dynamic Spatial Ontology", Spatial Cognition and Computation, 4: 1 (March 2004), 69–103.
15. Barry Smith and Pierre Grenon, "The Cornucopia of Formal-Ontological Relations", Dialectica, 58: 3 (2004), 279–296.
16. Barry Smith, Werner Ceusters, Bert Klagges, Jacob Köhler, Anand Kumar, Jane Lomax, Chris Mungall, Fabian Neuhaus, Alan Rector and Cornelius Rosse, "Relations in Biomedical Ontologies", Genome Biology (2005), 6 (5), R46. PMC1175958
17. David P. Hill, Barry Smith, Monica S. McAndrews-Hill, Judith A. Blake, "Gene Ontology Annotations: What they mean and where they come from", BMC Bioinformatics, 2008; 9(Suppl 5): S2. PMC2367625
18. Thomas Bittner, Maureen Donnelly and Barry Smith, "A Spatio-Temporal Ontology for Geographic Information Integration", International Journal for Geographical Information Science, 23 (6), 2009, 765-798.
19. Barry Smith and Werner Ceusters, "Ontological Realism as a Methodology for Coordinated Evolution of Scientific Ontologies", Applied Ontology, 5 (2010), 139–188. PMC3104413
20. Barry Smith and Kevin Mulligan, "Pieces of a Theory", in Barry Smith (ed.), Parts and Moments. Studies in Logic and Formal Ontology, Munich: Philosophia, 1982, 15–109.
21. Pierre Grenon, Barry Smith and Louis Goldberg, "Biodynamic Ontology: Applying BFO in the Biomedical Domain", in D. M. Pisanelli (ed.), Ontologies in Medicine: Proceedings of the Workshop on Medical Ontologies, Rome October 2003 (Studies in Health and Technology Informatics, 102 (2004)), Amsterdam: IOS Press, 2004, 20–38.
22. Fabian Neuhaus, Pierre Grenon and Barry Smith, "A Formal Theory of Substances, Qualities, and Universals", Achille Varzi and Laure Vieu (eds.), Formal Ontology and Information Systems. Proceedings of the Third International Conference (FOIS 2004), Amsterdam: IOS Press, 2004, 49–58.
23. Barry Smith, "The Logic of Biological Classification and the Foundations of Biomedical Ontology", in Petr Hájek, Luis Valdés-Villanueva and Dag Westerståhl (ed.), Logic, Methodology and Philosophy
BFO 2.0 规范与用户指南

===== [原文第 96 页] =====

of Science. Proceedings of the 12th International Conference, London: King's College Publications, 2005, 505–520.
24. Barry Smith, "Against Fantology", in Johann C. Marek and Maria E. Reicher (eds.), Experience and Analysis, Vienna: HPT&ÖBV, 2005, 153–170.
25. Barry Smith, Waclaw Kusnierczyk, Daniel Schober, Werner Ceusters, "Towards a Reference Terminology for Ontology Research and Development in the Biomedical Domain", O. Bodenreider, ed., Proceedings of KR-MED, 2006, 57-66. Also available online at: http://ceur-ws.org/Vol-222.
26. Robert Arp and Barry Smith, "Function, Role, and Disposition in Basic Formal Ontology", Proceedings of Bio-Ontologies Workshop (ISMB 2008), Toronto, 45-48.Revised version.
27. Richard H. Scheuermann, Werner Ceusters, and Barry Smith, "Toward an Ontological Treatment of Disease and Diagnosis", Proceedings of the 2009 AMIA Summit on Translational Bioinformatics, 2009, 116-120.
28. Albert Goldfain, Barry Smith and Lindsay G. Cowell, "Dispositions and the Infectious Disease Ontology", in Antony Galton and Riichiro Mizoguchi (eds.), Formal Ontology in Information Systems. Proceedings of the Sixth International Conference (FOIS 2010), Amsterdam: IOS Press, 2010, 400-413.
29. Lars Vogt, "Spatio-structural granularity of biological material entities", BMC Bioinformatics, Vol. 11, Issue 1, May 2010.
30. Pierre Grenon: "Spatio-temporality in Basic Formal Ontology: SNAP and SPAN, Upper-Level Ontology, and Framework for Formalization", IFOMIS Technical Report, 2003.
31. Pierre Grenon: "BFO in a Nutshell: A Bi-Categorial Axiomatization of BFO and Comparison with DOLCE", IFOMIS Technical Report, 2003.
32. Pierre Grenon: "Nuts in BFO's Nutshell: Revisions to the Bi-Categorial Axiomatization of BFO", IFOMIS Technical Report, 2003.
BFO 2.0 规范与用户指南

===== [原文第 97 页] =====

33. Pierre Grenon, "The Formal Ontology of Spatio-Temporal Reality and its Formalization," in Foundations and Applications of Spatio-Temporal Reasoning, H. Guesguen, D. Mitra, and J. Renz (eds.), Amsterdam: AAAI Press, 2003, 27-34.
34. Maureen Donnelly, "On parts and holes: the spatial structure of the human body", IFOMIS REPORTS, 03/2003.
35. Thomas Bittner, "Axioms for Parthood and Containment Relations in Bio-Ontologies", in Hahn, U. (ed.), Proceedings of the First International Workshop on Knowledge Representation in Medicine (KR-Med04), CEUR Workshop Proceedings, vol. 102, 4-11.
36. Thomas Bittner and Maureen Donnelly, "Logical Properties of Foundational Relations in Bio-Ontologies", Artificial Intelligence in Medicine, 39 (2007), 197-216. ftp
37. Maureen Donnelly, Thomas Bittner and Cornelius Rosse, "A Formal Theory for Spatial Representation and Reasoning in Biomedical Ontologies," Artificial Intelligence in Medicine, 36(2006), 1-27.
38. Maureen Donnelly, "Relative Places", Applied Ontology,1 (2005), 55-75. ftp
39. Maureen Donnelly, "A Formal Theory for Reasoning about Parthood, Connection, and Location", Artificial Intelligence, 160 (2004), 145-172.
40. Thomas Bittner and Maureen Donnelly, "A temporal mereology for distinguishing between integral objects and portions of stuff," in R. Holte and A. Howe (eds.), Proceedings of the Twenty-Second AAAI Conference on Artificial Intelligence (AAAI-07), 287-292.
41. Maureen Donnelly, "Containment Relations in Anatomical Ontologies" in Proceedings of Annual Symposium of the American Medical Informatics Association (AMIA), 2005, 206-10.
42. Ingvar Johansson, "Functions, Function Concepts, and Scales", The Monist 87 (2004), 96-114.
43. Cornelius Rosse and J. L. V. Mejino Jr., "A reference ontology for biomedical informatics: the Foundational Model of Anatomy", Journal of Biomedical Informatics, 36 (2003), 478-500.
BFO 2.0 规范与用户指南

===== [原文第 98 页] =====

44. Cornelius Rosse and J. L. V. Mejino Jr., "The Foundational Model of Anatomy Ontology", in A. Burger, D. Davidson, and R. Baldock, eds., Anatomy Ontologies for Bioinformatics: Principles and Practice, London: Springer, 2007, 59-117.
45. Bernard Harrison, Form and Content, Oxford: Blackwell, 1973.
46. Peter M. Simons, Parts: A Study in Ontology, Oxford: Oxford University Press, 1987.
47. Roman Ingarden, Man and Value, Munich: Philosophia, 1983.
48. Roberto Casati and Achille Varzi, Holes and Other Superficialities, Cambridge, MA: MIT Press, 1994.
49. Max J. Egenhofer and David M. Mark, "Naive Geography", in A. U. Frank and W. Kuhn, (eds.), Spatial Information Theory: A Theoretical Basis for GIS, Berlin: Springer-Verlag (Lecture Notes in Computer Sciences No. 988), 1995, 1-15.
50. Bernard de Bono, Robert Hoehndorf, Sarala Wimalaratne, George Gkoutos, and Pierre Grenon, "The RICORDO approach to semantic interoperability for biomedical data and models: strategy, standards and solutions", BMC Research Notes 2011, 4:313.
51. Kerry Trentelman, Alan Ruttenberg and Barry Smith, "An Axiomatisation of Basic Formal Ontology with Projection Functions", Advances in Ontologies, Proceedings of the Sixth Australasian Ontology Workshop, Adelaide, 7 December 2010, Kerry Taylor, Thomas Meyer and Mehmet Orgun (eds.), 2010, Sydney: ACS, 71-80.
52. Roberto Casati and Achille C. Varzi, "Spatial Entities", in: Oliviero Stock (ed.), Spatial and Temporal Reasoning, Dordrecht: Kluwer, 1997, pp. 73-96.
53. Antony Galton and Riichiro Mizoguchi, "The water falls but the waterfall does not fall: New perspectives on objects, processes and events", Applied Ontology, 4 (2), 2009, 71-107.
54. Fred Dretske, "Can events move?", Mind, 76:479–92, 1967.
55. D. H. Mellor, Real Time, Cambridge: Cambridge University Press, 1981.
56. P. M. S. Hacker, "Events and objects in space and time", Mind, 91:1–19, 1982.
BFO 2.0 规范与用户指南

===== [原文第 99 页] =====

57. W. Charlton. Aristotle's Physics, Books I and II, translated with Introduction and Notes.
58. Barry Smith, "Husserl, Language and the Ontology of the Act", in D. Buzzetti and M. Ferriani (eds.), Speculative Grammar, Universal Grammar, and Philosophical Analysis of Language, Amsterdam: John Benjamins, 1987, 205–227.
59. Kevin Mulligan, "Promising and Other Social Acts", in K. Mulligan (ed.), Speech Act and Sachverhalt: Reinach and the Foundations of Realist Phenomenology, Dordrecht/Boston/Lancaster: Nijhoff, 1987, 1–27.
60. Eddy Zemach, "Four Ontologies", Journal of Philosophy 23 (1970), 231-247.
61. Werner Ceusters and Barry Smith, "A Unified Framework for Biomedical Terminologies and Ontologies", Proceedings of Medinfo 2010, Cape Town, South Africa (Studies in Health Technology and Informatics 2010, 160) 1050-1054.
62. Peter T. Geach, "Some Problems about Time," Proceedings of the British Academy, 51 (1965), 321-36. Reprinted in P. T. Geach, Logic Matters (Oxford: Basil Blackwell, 1972).
63. Thomas Bittner and Barry Smith, "A Theory of Granular Partitions", in K. Munn and B. Smith (eds.), Applied Ontology: An Introduction, Frankfurt/Lancaster: ontos, 2008, 125-158.
64. Edmund Husserl, Logical Investigations, 2 vols., Eng. trans. by J. N. Findlay, 1970, London: Routledge and Kegan Paul, 1970.
65. Fabrice Correia, Existential Dependence and Cognate Notions, 2005, Munich: Philosophia Verlag.
66. Barry Smith, "Truthmaker Realism", Australasian Journal of Philosophy, 77 (3) (1999), 274–291.
67. Werner Ceusters, "Towards a Realism-Based Metric for Quality Assurance in Ontology Matching", Formal Ontology in Information Systems (FOIS 2006), Brandon Bennett and Christiane Fellbaum (eds.), New York: IOS Press, 2006, 321-332.
68. Werner Ceusters, F. Steurs, P. Zanstra, E. Van Der Haring, Jeremy Rogers, "From a Time Standard for Medical Informatics to a Controlled Language for Health," International Journal of Medical Informatics, 1998. 48 (1-3), 85-101.
BFO 2.0 规范与用户指南

===== [原文第 100 页] =====

69. Antony Galton, Qualitative Spatial Change, Oxford: Oxford University Press, 2000.
70. Brandon Bennett, "Space, time, matter and things", in C. Welty and B. Smith (eds.), Proceedings of the 2nd international conference on Formal Ontology in Information Systems(FOIS 2001), 105-116.
71. Ingvar Johansson, "Determinables as Universals", The Monist, 83 (1), 2000, 101-121.
72. Barry Smith, "Characteristica Universalis", in K. Mulligan (ed.), Language, Truth and Ontology, Dordrecht/Boston/London: Kluwer, 1992, 48–77.
73. Barry Smith and Roberto Casati, "Naive Physics: An Essay in Ontology", Philosophical Psychology, 7/2 (1994), 225-244.
74. Ludger Jansen and Stefan Schulz, "Grains, components and mixtures in biomedical ontologies", Journal of Biomedical Semantics 2011, 2(Suppl 4):S2.
75. E. Jonathan Lowe, "Ontological Dependence", The Stanford Encyclopedia of Philosophy (Spring 2010 Edition), Edward N. Zalta (ed.).
76. Thomas Bittner, Maureen Donnelly and Barry Smith, "Individuals, Universals, Collections: On the Foundational Relations of Ontology", in: A.C. Varzi and L. Vieu (eds.), Proceedings of the Third Conference on Formal Ontology in Information Systems (FOIS 2004), Amsterdam: IOS Press, 37-48.
77. Janna Hastings, Colin Batchelor and Stefan Schulz, "Parts and wholes, shapes and holes in living beings", in O. Kutz, J. Hastings, M. Bhatt and S. Borgo (eds.), Proceedings of the first SHAPES workshop (SHAPES 1.0), CEUR-WS Volume 812.
78. Ludger Jansen, Stefan Schulz: "The Ten Commandments of Ontological Engineering", in Proceedings of the 3rd Workshop of Ontologies in Biomedicine and Life Sciences (OBML), Berlin, October 2011
79. Colin Batchelor, Janna Hastings and Christoph Steinbeck, "Ontological dependence, dispositions and institutional reality in chemistry", in Antony Galton and Riichiro Mizoguchi (eds.), Formal Ontology in Information Systems. Proceedings of the Sixth International Conference (FOIS 2010), Amsterdam: IOS Press, 2010, 271-284.
BFO 2.0 规范与用户指南

===== [原文第 101 页] =====

80. Nicola Guarino, "Some Ontological Principles for Designing Upper Level Lexical Resources", in Proceedings of the First International Conference on Language Resources and Evaluation, Granada, 1998, 527–534.
81. Ingvar Johansson, "Four Kinds of 'Is A' Relation", in Katherine Munn and Barry Smith (eds.), Applied Ontology: An Introduction, Frankfurt: ontos, 2008, 235-254.
82. Lars Vogt, Peter Grobe, Björn Quast, Thomas Bartolomaeus, "Accommodating Ontologies to Biological Reality – Top-Level Categories of Cumulative-Constitutively Organized Material Entities", PLoS One, 2012; 7(1): e30004.
83. Alan L. Rector Modularisation of domain ontologies implemented in Description Logics and related formalisms including OWL, Proceedings of K-CAP 2003.
84. Ingvar Johansson, 'Determinables are Universals,' The Monist, 83 (2000), 101–121.
85. Bernard de Bono, Robert Hoehndorf, Sarala Wimalaratne, George Gkoutos and Pierre Grenon, "The RICORDO approach to semantic interoperability for biomedical data and models: strategy, standards and solutions", BMC Research Notes 4 (2011), 31.
86. Giuseppe Peano, "The principles of arithmetic, presented by a new method", in Jean van Heijenoort (ed.), A Source Book in Mathematical Logic, 1879–1931. Harvard University Press, 1967, 83–97.
87. Roman Ingarden, Time and Modes of Being, translated by Helen R. Michejda, Springfield, Illinois: Charles C. Thomas, 1964.
88. José L.V. Mejino, Jr, Augusto V. Agoncillo, Kurt L. Rickard, and Cornelius Rosse, "Representing Complexity in Part-Whole Relationships within the Foundational Model of Anatomy", AMIA Annual Symposium, Proceedings, 2003, 450–454.
89. Ludger Jansen, "Tendencies and Other Realizables in Medical Information Sciences", The Monist, 90 (4), 2007, 534-555.
90. Andrew D. Spear, Werner Ceusters, Barry Smith, "Functions in Basic Formal Ontology", Applied Ontology, 11 (2), (2016), 103-128.
BFO 2.0 规范与用户指南

===== [原文第 102 页] =====

91. Albert Goldfain, Barry Smith, Sivaram Arabandi, Mathias Brochhausen, William R. Hogan, "Vital Sign Ontology", Proceedings of the Workshop on Bio-Ontologies, ISMB, Vienna, June 2011, 71-74.
BFO 2.0 规范与用户指南
