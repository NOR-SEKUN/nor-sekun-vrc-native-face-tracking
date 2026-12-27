# 通用迁移操作与验收

根据目标工程的实际配置选择迁移方案，并用当前 SDK 验证。

## A. 输入与基线

收集最少必要信息：工程根、场景及唯一 Avatar 根、旧面捕商品/框架、正常旧版样本（若无则记录缺少基线）、硬件/输入（PICO、Quest、其他）、需要保留的菜单和特殊表情、是否仅 PC、是否希望远端测试。不要索取账号密码或原始脸部录像。只在用户正在测试时读取相关本地参数，采样完立即停止；输出范围/变化，不保存个人面捕记录。

1. 项目/版本：读取 ProjectVersion.txt 与 Packages/manifest.json、已安装 SDK/框架版本；确认 SDK Inspector 支持原生 Face Tracking 和 Parameter Behaviors。确认打开的场景及 Avatar 是否有未保存改动。Unity MCP 使用选定工程的实例，不硬编码端口、安装路径或 InstanceID。
2. Avatar Descriptor：Enable Face Tracking、Use All Tracking Keys、Face Tracking Meshes、Blendshapes Sets、Parameter Behaviors、Eye Look（gaze/eyelids）、LipSync/Viseme Mesh、Expression Parameters 与菜单、基础/特殊 Playable Layers。
3. 网格/动画：逐 SkinnedMeshRenderer 枚举形态键名、非零默认权重、实际顶点变形，解析 AnimationClip 曲线绑定（路径+组件类型+属性），核对骨骼路径、特殊形态（非标准舌头/眼睑/效果）、自定义捏脸动画及形态键同步。名称似乎吻合不等于位移相同。
4. Animator 图：收集所有 Float/Bool/Int，BlendTree 阈值、参数消费者、Parameter Driver、写默认值/Write Defaults、Animator Tracking Control、Layer Control、IsLocal/Remote 分支、手势/AFK/Station 等。旧工程中不可忽略禁用的对象、MA/NDMF 的构建期生成逻辑；源场景层数不等于最终层数。
5. 预算：优先取 SDK/NDMF 实际构建统计，记录同步 bit、普通表达参数与 Animator 内部参数区别、Face Tracking Operations 和 Forwarded Parameters 评级。转发会影响性能评级，仅保留必要的转发。
6. 留存：原有工作场景和资源不覆盖；若源场景未保存，不主动把用户其他改动写盘；另存独立测试 prefab/场景与必要资产，在备份/验证清单记录源、新资产、修改项、哈希或 diff、恢复方法。源包更新时需要重新审查。

## B. 路线选择与构造

### B1 原生直驱适合简单模型

1. SDK Face Tracking Enable、Use All Tracking Keys；选择实际有有效形态键的网格，按原生键绑定 Blendshapes Set。自动匹配只是候选；逐一核对左右、嘴/眼极性、强度、互斥和重复驱动。
2. 多 Mesh 时同名形态键可能同时受驱动，验证不会误影响衣物/另一张脸。权重范围通常 0–1 对应 Unity BlendShape 0–100；注意模型自定义乘数。
3. Eye Look 模式选 Bone Rotation / Face Tracking / Both，按眼球是骨骼、形态键或混合设计；Eyelids Type Face Tracking 适合原生眼睑；已有自定义眼睑系统则先分析再选择。LipSync 需要与现有 Viseme 模式配合，必要时使用 Viseme Blend Shape Face Tracking 和 Viseme Dampen；已经正常的嘴部不要盲改。
4. 不要用自动匹配覆盖模型捏脸、特殊效果、手势动画；如果证据不足考虑 B2。

### B2 保留下游逻辑的桥接方案

旧输入与下游 FX 解耦：先找真正被消费的连续值（而非量化 bit），绘制：

原生 Unified Expressions → Descriptor Parameter Behavior → 旧逻辑消费的 Float → 现有平滑/修正/BlendTree/形态键/眼球/效果

- Parameter Behavior Target = Forward to Animator。源输入是 SDK 的 Unified Expressions 键；只按目标模型实际使用的连续值建立映射，确保同名 Float 不被改成 Bool 或 Int；需要有符号值时 Custom 可返回 -1～1，非 Custom 合并通常 0～1。根据旧动画测出眼睑中性值和开合方向。分别核对左右眼在 BlendTree 中的方向和极性，验证相反表情的差值是否符合实际输入范围。
- 旧表达式参数、菜单开关、Binary 量化、Decoder、Smooth/Correct 层分别处理；纯转发可不配置 Face Tracking Meshes/Blendshapes Sets。对已正常的形态键曲线及下游层保持原样。旧 Local/Remote 不同分支可能继续从旧同步值读数据或覆盖新 Float。必要时复制旧输入层并让远端、局部均消费原生转发，保留现有平滑/纠正与手势逻辑。仅在验证不再被读取/写入时去除旧同步/量化项，保留下游仍在使用的 Animator Float。
- 原生 tracking 数据由 VRChat 自行同步，远端也运行转发。保留需要独立同步的菜单和功能参数；不能简单保证每个模型降到相同 bit。
- 可使用 SDK 自带验证器；不同 SDK 版本的字段、限制和评级可能不同。先核对本地 API 与官网，不要读写不存在的 SerializedProperty，也不能用替代 SDK 内部字段绕过验证。当前官方文档规定 Custom Forward to Animator 支持有符号输出，表达式长度、token 和指令预算均有限；实际 SDK 校验结果为准。

## C. 眼部不动的分层决策

| 检查 | 能判断什么 | 下一步 |
|---|---|---|
| 同一设备下旧版也不动 | 可能是设备、权限、校准、捕捉源或客户端 | 先检查追踪模块、连接和 VRChat 设置，勿改模型 |
| 旧版眼嘴正常，原生版眼不动 | 硬件及旧链路可用 | 查原生输入 |
| 原生 Debug UI EyeClosedLeft/Right、EyeLook* 随动作变 | 数据已进原生系统 | 查 tracking 控制、描述器设置和转发 |
| 原生输入在变化，Animator 眼睑、视线或眉部参数固定 | 需区分控制权冲突与转发问题 | 检查启用原生眼部模式、跟踪控制权及转发 |
| 旧 Float 在变，但面部不动 | 下游竞争、绑定或写入问题 | 查 BlendTree/网格/参数曲线/Layer Weight/Write Defaults |
| 嘴部正常、眼部不动 | 仅眼部链路故障的线索 | 保留嘴部，针对眼部修复 |

VRChat 本地只读 OSC 状态：/avatar/avatarfullfacetracking 表示描述器支持原生全脸 FT；/avatar/parameters/UserEyeTracking 与 UserFaceTracking 表示可用性，并不能通过写入打开追踪。/tracking/face/v1 是原生输入地址，不必也不应伪造用户数据以替代头显测试。先核实 VRCFT 当前版本及输出模式。旧参数为零时，另查原生输入是否有效。用 VRChat 调试 UI 观察原生值（版本界面名称可能改变）；如果 OSCQuery 暴露旧 Animator Float，可读取本地地址并仅比较变化范围。无实时设备不能宣称真实硬件已经正常。

### 遍历 Tracking Control 和覆盖控制器

1. 递归枚举 Descriptor 的 baseAnimationLayers 与 specialAnimationLayers 的 runtime controller，及 MA Merge Animator 等实际合并来源（含禁用对象有意用于切换的情况）。
2. 对 AnimatorController 递归遍历每个 layer.stateMachine.states 和子 stateMachines；检查 state.behaviours，必要时检查 state machine 行为。记录 controller asset、逻辑路径、类型、trackingEyes 的枚举名称、进入条件、是否启用跟踪、可影响的分支。
3. 对 AnimatorOverrideController 先保存 GetOverrides 全部 clip 配对，再递归追踪 runtimeAnimatorController；不能只用 OfType<AnimatorController> 筛选从而漏掉 override 的 base。若确需改 base，复制一份独立 controller，恢复完整 override 配对（验证原 clips 能对应新 base；不能仅按同名猜配），复制 override asset 或创建新实例并只把测试 Avatar 相关引用指向它。检查重复层合并、其它组件生成的 controller。
4. 追踪启用路径中的 VRCAnimatorTrackingControl → Eyes & Eyelids / trackingEyes。若旧系统设置 Animation 是因为旧 FX 手工驱动眼睑，为迁移原生模式需要将相应启用状态改为 Tracking，或新增基于原生追踪可用性的分支。保留用户明确需要的手势控制、AFK、Station、Menu off、无设备回退；别全局覆盖 Mouth/Jaw 或其它身体部位。具体状态逻辑、源路径和改动理由必须记入报告。
5. 实际构建成功后再读最终合并 controller。可在隔离构建副本审计 NDMF 生成图；若工具可解析本地 VRC bundle，只读核对实际生效的状态名、behaviour 与参数。不要把发行版 assetbundle 或未授权模型内容打包外传。最终包仍有 Animation 不必然错误，须识别是否在正常追踪路径进入。

### 现场保护与交付

按 [连接流程](connection.md) 确认实例与作用范围。使用 Editor API 修改前再次核对场景、源引用、版本和未保存状态。可用独立 Prefab、预览场景与 Undo 组。若有多个头像同时启用，优先提供只启用副本的独立测试场景，不擅自停用无关角色。标明原件、副本、可还原方式和测试入口。保存后重载核对，不引用临时构建目录。清理时只处理本轮生成且已核对引用的临时产物。

## D. 按证据分层测试

1. **原件和副本**。见 [网格检查](mesh-review.md)。比较同机位、同光照的中性外观。原版缺键时建立单独的可工作对照，明确说明补了什么。按构建后的有效路径和形态名核对新增缺失与原有可选缺项。
2. **本地预处理**。在独立副本跑获准的 NDMF/SDK 检查。复查最终转发规则、对应 Float、实际读取端、动画与 Driver 回写、同步位宽和操作量。保留本地/远端平滑与独立菜单的已有语义。原有警告、迁移新增和未验证事项分列。不要以源 Inspector 统计代替构建结果。
3. **动画模拟**。用相同姿态、默认权重、帧率、平滑时间、开关和信号输入对照新旧 FX。测中性、左右单眼、双眼、四向视线、眉毛、微笑加张嘴、说话、舌头、菜单、手势、AFK、Station 和退出恢复。比较最大差与实际有非零位移的键或骨骼，不能只看新旧差值为零。直接写入转发后的 Float 跳过了原生接收和公式执行。模拟 IsLocal=false 不等于远端实测。
4. **Gesture Manager**。多 Avatar 时读取 Play Mode 里的真实绑定，如 Controlling Avatar、Module 的 AvatarDescriptor 或 Animator。确认目标全路径、是否开启原生模式和目标参数，不能仅看层级勾选、选中对象或参数同名。若控制旧版，立即告知并给出切换目标；用户正在测试时不擅自重绑、切换模式或保存场景。若当前版本提供 Controlling Avatar 和参数调试面板，可在确认目标后搜索实际使用的 Float，按已验证的中性值和范围手填测试。先核对眼嘴开关及表情优先级，测试结束恢复。独立测试场景不一定包含 Gesture Manager，先核实。
5. **相机或 OSC**。先区分 Unity 场景相机、真人摄像头、追踪器、数据转换与接收端。核对已安装版本支持的输入协议。即使能接收 `/avatar/parameters/<参数名>`，也需单独验证是否能解析原生 `/tracking/face/v1` 或自行采集人脸。未验证转换与接收链路时只报告可行条件，不代用户启用摄像头、监听端口或录制。
6. **客户端**。仅在已授权的范围内启动 Build & Test，用本版 SDK 面板或已验证签名的公开 API。可用短英文测试名减少路径问题。确认加载的是同一构建；加载错误先查本地包、路径与日志。仅用户确认的实机项目记为通过。真实远端、平台和线上发布另列。逐项填写 [验收清单](acceptance-checklist.md)。

## E. 参考（实施前看当前版本）

- VRChat Face Tracking: https://creators.vrchat.com/avatars/face-tracking/
- VRChat OSC Face Tracking: https://creators.vrchat.com/avatars/face-tracking/osc/
- VRChat State Behaviors: https://creators.vrchat.com/avatars/state-behaviors/
- VRChat Performance Ranks: https://creators.vrchat.com/avatars/avatar-performance-ranking-system/
- VRChat Public SDK API: https://creators.vrchat.com/sdk/public-sdk-api/
- Unity MCP: https://github.com/CoplayDev/unity-mcp
- VRCFaceTracking: https://github.com/benaclejames/VRCFaceTracking
- Official Codex Skills: https://developers.openai.com/codex/skills
