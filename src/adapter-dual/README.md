# L6VoiceKeyAdapter V3 双键预研核心（非 APK）
用户确认：星号长按 → 微信原生短按确认；右侧左下角菜单键长按 → 微信原生长按取消。保留所有原车短按、DuerOS、HiCar，滚轮 OK 备用。
静态证据：HardKeyService.apk classes.dex KeyCodeExt 的 KEYCODE_MENUBTNST=6、KEYCODE_CUSTOMBTNST=17；HardKeyService.<clinit> 0x144dbc 中 6→200082（指令偏移 0xf3–0xfe），17→119（0x123–0x12d）。物理菜单键对应关系、两键实际 Binder 编号仍待实测。微信 classes.dex com.tencent.mm.at.c.b.a 的 code_item 0x4340bc：消息键事件 aAp=1，packed-switch 0x74：2→0x114（UP），3→0x105（LONG_CLICK），后者调用 abw；voicereco.a.abw code_item 0x5c8a10。具体业务仍取决于原生会话状态。

## 构建与测试
```
mkdir -p out/core out/test
javac --release 8 -d out/core src/l6/*.java
javac --release 8 -cp out/core -d out/test $(find test -name '*.java')
java -cp out/core:out/test l6.AdapterTest
```
38 项 JVM 模拟测试通过，测试桩不包含在交付 JAR。源代码是核心，不是可安装 APK。

## 宿主接入门槛
使用真实 Binder 回调、主 Looper 串行、SystemClock.elapsedRealtime。仅在 UP 时识别 1500–5000ms 长按，350ms 去重；短按、缺 UP、CANCEL、重叠按键或按压期间会话改变不触发。不得拦截、修改 OEM 服务。Guard 必须提供已实测映射、可靠停车状态、登录、原车空闲、原生状态与动作许可、音频独立证据以及真实会话编号；未知或过期状态拒绝，不得硬编码 YES。取消只在可信 ACTIVE 会话且许可时分发；允许微信自己的录音处于活动状态，但不得抢占其他应用。每次分发后等待带 token 的原生状态转换回调；取消后只有原生 IDLE 且音频释放确认才恢复，不能以悬浮窗消失或超时代替。WAIT_SETTLED 期间不再分发（包含取消），因此必须及时接入真实状态转换回调，否则故障闭锁。原生会话与音频状态提供者尚未实现。必须验证 V2 类结构和第三方 APK 安全；无实车验证、无 Android APK 封包。

## 实车验证（停车）
Bugjaeger shell：logcat -d -v threadtime -s HardKeyService HardKeyAdapterService InputServiceLog-KeyCodeActionImpl > /sdcard/l6_dual_key.txt
分别长按星号和右侧左下角各三次，间隔五秒，核对 DOWN/UP 及编号，确认没有原车短按副作用。另导出当前微信 V2（pm path com.tencent.mm），后续集成前验证真实会话状态与音频释放。
