package l6;
import static l6.L6VoiceKeyAdapter.Status.*;
import static l6.L6VoiceKeyAdapter.Event.*;
import static l6.L6VoiceKeyAdapter.Result.*;
public final class AdapterTest {
 static int count; static void ok(boolean v,String name){if(!v)throw new AssertionError(name);System.out.println("PASS "+(++count)+" "+name);}
 static class Rig {
 long now=1000, age=0; int calls; boolean fail;
 L6VoiceKeyAdapter.Status parked=YES,route=YES,account=YES,oem=YES,audio=YES,ready=YES;
 L6VoiceKeyAdapter a=new L6VoiceKeyAdapter(()->now,()->new L6VoiceKeyAdapter.Snapshot(now-age,parked,route,account,oem,audio,ready),()->{calls++;if(fail)throw new Exception();return true;});
 L6VoiceKeyAdapter.Result tap(long duration){a.onKey(119,DOWN);now+=duration;return a.onKey(119,UP);}
 }
 public static void main(String[] args)throws Exception{
 Rig r=new Rig();ok(r.tap(2000)==IGNORED&&r.calls==0,"default disabled");
 r.route=UNKNOWN;ok(!r.a.enable(),"unknown route blocks");r.route=YES;r.parked=UNKNOWN;ok(!r.a.enable(),"unknown park blocks");r.parked=YES;r.account=NO;ok(!r.a.enable(),"logged out blocks");r.account=YES;r.oem=NO;ok(!r.a.enable(),"OEM busy blocks");r.oem=YES;r.age=501;ok(!r.a.enable(),"stale snapshot blocks");r.age=0;ok(r.a.enable(),"verified opt-in");
 ok(r.a.onKey(3,DOWN)==IGNORED,"other key ignored");ok(r.a.onKey(119,UP)==IGNORED,"orphan up ignored");ok(r.tap(100)==IGNORED&&r.calls==0,"short press ignored");
 r.a.onKey(119,DOWN);r.now+=100;r.a.onKey(119,CANCEL);ok(r.a.onKey(119,UP)==IGNORED,"cancel clears press");
 r.a.onKey(119,DOWN);r.now+=30;r.a.onKey(119,DOWN);r.now+=1600;ok(r.a.onKey(119,UP)==DISPATCHED&&r.calls==1,"one dispatch despite repeated down");
 ok(r.tap(2000)==IGNORED&&r.calls==1,"session busy blocks repeats");ok(!r.a.onNativeSessionEnded(r.a.pendingSessionToken()-1),"stale session callback ignored");r.audio=NO;ok(!r.a.onNativeSessionEnded(r.a.pendingSessionToken()),"no release evidence blocks rearm");r.audio=YES;ok(r.a.onNativeSessionEnded(r.a.pendingSessionToken()),"native end plus idle evidence rearm");r.now+=500;ok(r.tap(2000)==DISPATCHED&&r.calls==2,"second session dispatches");
 r.a.onDisconnect();ok(!r.a.enable(),"disconnect cannot clear pending audio");ok(r.a.onNativeSessionEnded(r.a.pendingSessionToken())&&r.a.enable(),"explicit re-enable after release");
 r.a.onKey(119,DOWN);r.now+=100;r.route=UNKNOWN;ok(r.a.onKey(119,UP)==BLOCKED&&r.calls==2,"route loss between down/up blocks");r.route=YES;r.a.enable();r.fail=true;ok(r.tap(2000)==FAULT,"dispatch failure latched");ok(r.tap(2000)==IGNORED,"fault prevents auto retry");
 Rig q=new Rig();ok(q.a.enable(),"star opt-in");
 ok(q.tap(1499)==IGNORED,"below minimum ignored");ok(q.tap(5001)==IGNORED,"over maximum ignored");
 ok(q.a.onKey(200231,DOWN)==IGNORED&&q.a.onKey(200231,UP)==IGNORED,"OEM voice key untouched");
 ok(q.tap(1500)==DISPATCHED,"minimum inclusive");ok(q.a.onNativeSessionEnded(q.a.pendingSessionToken()),"release before next gesture");
 q.now+=500;ok(q.tap(5000)==DISPATCHED,"maximum inclusive");
 Rig k=new Rig();k.a.enable();k.a.onKey(119,DOWN);k.now+=2000;k.a.onDisconnect();ok(k.a.onKey(119,UP)==IGNORED&&k.calls==0,"missing UP on disconnect never triggers");
 Rig z=new Rig();z.a.enable();z.a.onKey(119,DOWN);z.now+=2000;z.oem=NO;ok(z.a.onKey(119,UP)==BLOCKED&&z.calls==0,"OEM busy at release blocks");
 NativeWechatVoice n=new NativeWechatVoice(AdapterTest.class.getClassLoader());com.tencent.car.sdk.hardware.a target=com.tencent.car.sdk.hardware.a.nG();ok(!n.dispatchMessageKey(),"no listeners: no dispatch");target.aAo.add(new Object());ok(n.dispatchMessageKey()&&target.calls==1&&target.last.aAp==1&&target.last.aAq==2,"native bridge exact event pair");ok(n.dispatchMessageKey()&&target.calls==2,"native bridge repeat without aAP");
 }
}
