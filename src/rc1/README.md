# 银河 L6 G733 / 车载微信 V3 RC1 功能候选版

2026-12-13。此包与 V3-DIAG 不同，已实际在新增 classes3.dex 中调用微信原生硬件事件分发器。不宣称 Android ART 或实车最终验收通过。仅停车、隔离环境测试，原第三方微信 Hook 仍未完整安全审计。

## 功能与实现
- 星号 119 长按释放 -> 原生 `(1,2)`；右侧左下 200082 长按释放 -> `(1,3)`；1500–8000 ms，350 ms 去重。原车按键不消费，语音键及原车短按不修改。
- Binder 多线程回调记录单调时间，通过主 Looper 串行处理，车辆属性读取在独立工作线程执行。服务重连使用新 callback；旧 callback 失效。注册失败/断连不执行功能。新输入取消待处理请求（重复 UP 忽略）。请求过期丢弃；缺失 UP 不触发。
- 原生账户检查 `com.tencent.mm.libwxclient.logic.account.a.yt()`，悬浮窗检查 `Settings.canDrawOverlays`，原生 view 对象身份一致，事件监听者非空。直接分发 `hardware.a.nG().a(event)`，不改 `aAP`、登录、消息发送、车速及原生音频逻辑。
- 新增可选 `android.car` shared library 和只读权限 `android.car.permission.CAR_POWERTRAIN`、`android.car.permission.CAR_SPEED`。读取标准 AAOS `GEAR_SELECTION` 与 `PERF_VEHICLE_SPEED`；要求 P=4，车速恰为零、状态 AVAILABLE、速度时间戳 <=2s，挡位二次复核；结果 <=350ms，请求 <=2s。缺失/拒绝/异常时不分发。车机实际是否支持这些属性未验证。无厂商特权调用、无写车辆属性、无自动授权。AAOS 文档：https://developer.android.com/reference/android/car/VehiclePropertyIds 、https://developer.android.com/reference/android/car/VehicleGear 、https://developer.android.com/reference/android/car/hardware/property/CarPropertyManager 。
- 确认时检查 AudioManager mode NORMAL、当前录音配置为空；新会话检查微信本地录音焦点标记 fKp。取消仅在原生 view 非空、mode NORMAL 时触发，取消后再次确认必须看到 view 变化、录音空闲、本地标记清除。原生焦点标记不等于系统焦点栈，未完成底层释放及 OEM 语音空闲验证。可能限制录音进行中确认和语音通话中的取消；未声称支持所有业务场景。无独立适配开关，停止微信或恢复 DIAG 即停止适配。阻塞的车辆读请求没有强制取消，工作线程若一直阻塞则不再触发。进程死亡由系统回收原回调，未验证所有重连情形。

## Review
基于实车通过的 `wechat_car_L6_V3_DIAG.apk`，除签名仅 AndroidManifest.xml、classes3.dex 改变。原 V1/V2 重建补丁、业务 DEX、UI 资源、SO 与 Hook 保持不变。新 DEX 8 类 27 方法。实际 DEX 模拟解释器 47 条路径通过，Android/微信接口为 mock，并非 ART 运行；不等同真实 G733 可用性。原签名证书复用，V1 jarsigner、V2 自编密码学检查、CRC、DEX SHA1/Adler32、指令分支及异常目标、Manifest 节点差异检查均通过。未使用官方 Android SDK 工具。

APK SHA-256: 19e893a3c330f1ff299c9850f22481a7c1d0503fe1fe9dfd175551c381fa379d
证书 SHA-256: 398ca39acc8ea05dd9e6a68cceffcb44f407b73059d299b26207f5614283a90c

## 重建
`python3 build_final.py wechat_car_L6_V3_DIAG.apk unsigned.apk`；`python3 test_dex.py unsigned.apk`。使用官方 zipalign/apksigner 与自有签名证书签名。现有签名私钥不包含。另附原 emitter 和测试解释器。原 `L6VoiceKeyAdapter` JVM 预研 JAR 未直接打入 APK，功能版由新的 DEX 实现，不冒用其45条 JVM 测试作为本包实测。

## 停车测试
从 DIAG 同签名覆盖安装；不要清除数据。确保已知的悬浮窗权限仍有效，勿为未信任的 APK 额外提权。仅在 P 挡、驻车、测试账号使用。先单击短按不触发微信，再长按星号 2 秒松开，长按左下角取消，再长按星号重复唤醒。收集日志 `logcat -d -v threadtime -s L6V3:I AndroidRuntime:E > /sdcard/l6_v3_rc1.txt`。预期 `V3 FUNCTION START`、`Binder registration returned OK`、`LONG accepted`、`VehicleReader: P gear and fresh zero speed`、`DISPATCH CONFIRM (1,2)` / `DISPATCH CANCEL (1,3)`。`BLOCK` 不代表按键失效，而表示检查未通过。若车况接口不支持或权限拒绝，不绕过安全门控。若出现故障，停止微信、保留日志并覆盖恢复 DIAG（签名、versionCode 一致，安装器仍可能限制）。
