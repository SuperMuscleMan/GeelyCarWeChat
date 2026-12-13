# L6VoiceKeyAdapter V3 星号长按预研核心（非 APK）

本包仅含 Java 8 核心代码、JVM 编译产物及测试桩。不会改变原车系统、申请录音、接管按键或对外暴露广播。未集成进微信，不能安装。测试桩只在 test 目录及测试 classpath 中，不包含在交付 JAR 中。

## 编译与复测
```
mkdir -p out/core out/test
javac --release 8 -d out/core src/l6/*.java
javac --release 8 -cp out/core -d out/test $(find test -name '*.java')
java -cp out/core:out/test l6.AdapterTest
```

## 集成契约
- 必须先核对实车 V2 APK 的版本、DEX 类结构、权限及安全审计结果。`NativeWechatVoice` 只调用原始 APK 中已核实的 public 类/方法/字段，未使用 setAccessible；aAp=1、aAq=2 与原始 Handler 构造事件一致。保留原始 aAP 和下游业务逻辑。
- 以 Android 主 Looper 串行处理真实 Binder 回调，使用 SystemClock.elapsedRealtime 作时钟。适配器本身不注册 Binder，不负责原厂路由，不调用音频申请或释放。禁止将原始广播作为可信授权。
- Guard 需由真实、受支持、已授权的车机状态提供者实现，包含停车状态、星号长按已验证无冲突、当前原车配置保持一致的状态、账号、原车通话/语音及安全界面空闲状态、音频空闲、原生监听就绪。没有可靠来源则返回 UNKNOWN；禁止硬编码 YES。时间戳来自真实采样时刻，不是在查询时刷新旧数据的时间戳。500ms 是原型上限，并非车厂安全认证。
- 原型只接受候选键码 119 的完整长按（1500–5000ms），在 UP 触发，350ms 去重；短按/取消/缺失 UP 不启动会话。原语音键 200231 不处理。用户已确认星号长按无可见原车操作，但尚缺 119 实车回调日志与完整回归。上述阈值是设计假设，待实车标定；不宣称已区分所有双击。禁止在未确认手势无冲突与音频互斥时启用；无需独占原车按键。
- dispatch 返回仅表示原生分发调用返回。进入 AWAIT_RELEASE，只有与本次会话匹配的 native end 事件加独立音频空闲证据才可重新进入 IDLE；不能以窗口消失或超时清除状态。发生异常不自动重试；断连或禁用不清除待释放标志。宿主须落实会话 token 关联、监听生命周期及 OEM 路由恢复；当前未实现这些车机接线。若运行中的安全状态变化，宿主必须采用原生取消机制及 OEM 回退；不得强行释放其他应用的焦点。
- 34 项 JVM 测试只验证核心和模拟 SDK，不等同于 ART、真实车机、实际微信语音入口、音频释放或手势无冲突验证。当前无 Android SDK 和 V2 文件；不提供所谓完整 V3 APK。

## 音频验证
停车，原车助手空闲，测试账号隔离。先确认微信 PID；按说明采集 before、during、after 三组系统状态，比较微信 UID/PID 的活动录音与焦点。历史日志不等于活动会话。若厂商 HAL 状态不显示，仍需厂商音频策略证据。不要录制原始音频。日志含可能的设备/账号信息，分享前可脱敏。

Bugjaeger Shell 中每个阶段执行（phase 分别替换为 before/during/after）：
```
phase=before; { date; pidof com.tencent.mm; dumpsys audio; dumpsys media.audio_policy; dumpsys media.audio_flinger; } > /sdcard/l6_audio_${phase}.txt
```
