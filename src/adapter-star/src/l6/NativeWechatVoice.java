package l6;

import java.lang.reflect.Method;
import java.lang.reflect.Field;
import java.util.List;

/** Source-level in-process bridge, tied to the audited SDK class layout.
 * Not a receiver, not a shell command, not a standalone app. The host must verify the exact
 * installed APK, preserve native safety checks, and invoke only via L6VoiceKeyAdapter.
 */
public final class NativeWechatVoice implements L6VoiceKeyAdapter.NativeVoice {
    private final ClassLoader loader;
    public NativeWechatVoice(ClassLoader loader) { this.loader=java.util.Objects.requireNonNull(loader); }
    @Override public boolean dispatchMessageKey() throws ReflectiveOperationException {
        Class<?> dispatcher=Class.forName("com.tencent.car.sdk.hardware.a",false,loader);
        Class<?> eventClass=Class.forName("com.tencent.car.sdk.hardware.b",false,loader);
        Method get=dispatcher.getMethod("nG");
        Method send=dispatcher.getMethod("a",eventClass);
        Field listeners=dispatcher.getField("aAo");
        Field key=eventClass.getField("aAp"), action=eventClass.getField("aAq");
        Object target=get.invoke(null);
        if(target==null) return false;
        Object registered=listeners.get(target);
        if(!(registered instanceof List) || ((List<?>)registered).isEmpty()) return false;
        Object event=eventClass.getConstructor().newInstance();
        // Exact pair emitted by SystemLaunchReceiver$a.handleMessage in classes2.dex.
        key.setInt(event,1); action.setInt(event,2);
        send.invoke(target,event); // retains downstream native login, speed and voice logic
        return true; // dispatch returned, not proof that recording or recognition began
    }
}
