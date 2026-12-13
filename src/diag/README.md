# 银河 L6 V3-DIAG 微信进程内集成验证版

**不是双键功能版。** 只验证微信进程内能否绑定 HardKeyAdapterService 并持续取得两个实体按键事件；不会唤醒、确认发送或取消微信。预研核心仍未转换为 DEX 或接入宿主。原车按键不被消费，不改变系统服务。

## 构建基线
- 原始 `车载微信-适配竖屏.apk` SHA256 `6504fb641d942121b695b2dc806cd3eed10807c718bc31f6e0da31a73f1088e6`。
- 当前没有实际安装的 V2 APK。按历史记录重新实现 V1 6 字节 NOP 启动补丁及 V2 9 项/26 处尺寸资源修改，不宣称字节级等同 V2。
- 新增一个非导出 ContentProvider 和 classes3.dex（4 类、14 个定义方法）；不新增权限。Provider 随默认应用进程启动，Binder 注册在独立线程；回调只记录 119、200082 的 DOWN/UP/CANCEL，不消费事件。不修改微信原生语音事件代码。
- 回调为进程生命周期注册，不在 Activity 离开时注销；退出测试使用 am force-stop com.tencent.mm，由原车 RemoteCallbackList 处理死亡回收。重连复用同一 callback；未验证实际后台回收及服务重连，不能用于正式部署。
- 未集成真实车况、会话及音频释放检查；不启用自动派发。原始第三方 Hook 仍在，未经完整恶意代码审计。

## 构建
Python3 标准库生成 DEX 和修改 AXML/ARSC；`python3 build.py '车载微信-适配竖屏.apk' unsigned.apk`。使用官方 zipalign/apksigner 签名（推荐）；实际交付使用 jarsigner 与 sign_v2.py 验证 V2 签名，没有官方 Android 工具或实车运行验证。新签名与 V2 不同，可能必须卸载旧版；卸载会删除本地数据。签名私钥未包含。

## 停车测试（隔离环境）
保留已安装 V2 的 APK 及所需数据，再安装本测试候选包。不要使用主力账号；当前包保留第三方 Hook。按需要先前已确认的悬浮窗配置才能使用原有微信 UI。启动后按星号和右侧左下角短按/长按，再切回音乐界面测试；不应出现自动微信语音唤醒。导出 `logcat -d -v threadtime -s L6V3Diag:I AndroidRuntime:E > /sdcard/l6_v3_diag.txt`。预期 `V3-DIAG START`、`bindService=true`、`Binder registration returned OK` 及两个按键事件。退出测试 `am force-stop com.tencent.mm`；若不正常恢复 V2。

## Review
相对原始 APK，非签名文件只有 classes.dex、resources.arsc、AndroidManifest.xml 改动，新增 classes3.dex。原始其他 DEX、SO、Hook 不变。全部 DEX SHA-1/Adler32、ZIP CRC、4 字节对齐、V1 jarsigner 及自编 V2 密码学验证通过。Manifest 除新 provider 外节点相同。独立 Java 核心 45 项测试重跑通过（非 APK 内运行）。无 ART verifier 或实车验证。
