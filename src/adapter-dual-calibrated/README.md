# L6VoiceKeyAdapter V3 双键预研核心（非 APK）

星号长按映射微信确认，右侧左下角长按映射取消。保留原车短按、DuerOS、HiCar。实车确认厂商键码 119 / 200082，微信内部事件 (1,2) / (1,3)。

## 构建与测试

```sh
mkdir -p out/core out/test
javac --release 8 -d out/core src/l6/*.java
javac --release 8 -cp out/core -d out/test $(find test -name '*.java')
java -cp out/core:out/test l6.AdapterTest
```

历史预研版 45 项 JVM 模拟测试通过，测试桩不是实际微信 SDK，不得打包进真实应用。1500–8000 ms 为预研参数，不是 RC3 的 1350 ms。Guard 必须接入可信停车、会话、音频、登录状态，未知或过期一律拒绝。WAIT_SETTLED 必须由实际相关会话转换回调解除，不能用定时器假定释放。原型不具备完整 Android 宿主接入，不可直接安装。
