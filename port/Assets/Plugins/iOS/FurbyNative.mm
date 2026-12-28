// arm64 replacements for the native code in the original armv7 Furby Boom binary.
// C# marshals `bool` returns as 4-byte ints, so those functions return int.
#import <AVFoundation/AVFoundation.h>
#import <UIKit/UIKit.h>
#include <stdint.h>

extern "C" {

// --- ComAir toy link: STUB. -1 is the game's "no signal"; 0 would look like valid data. ---
int ComAirInitialise() { return 0; }
int ComAirShutdown() { return 0; }
int ComAirDualBoostMode(int state) { return 0; }
int64_t ComAirReceive() { return -1; }
int ComAirSend(int64_t data, float volume) { return 0; }

// --- Audio hardware checks ---
int _isMicrophoneDisabled() {
    AVAudioSession *s = AVAudioSession.sharedInstance;
    if (s.recordPermission == AVAudioSessionRecordPermissionUndetermined)
        [s requestRecordPermission:^(BOOL granted) {}];
    return s.recordPermission == AVAudioSessionRecordPermissionDenied;
}
// The game insists on full phone volume so a Furby toy can hear it. The original forced the phone's
// volume up; here "Slide ON" only satisfies the game's check and never changes the real volume.
static float s_requestedVolume = -1;
float _getHardwareVolume() {
    float real = AVAudioSession.sharedInstance.outputVolume;
    return s_requestedVolume > real ? s_requestedVolume : real;
}
void _setHardwareVolume(float newVolume) { s_requestedVolume = newVolume; }
int _areHeadphonesPluggedIn() {
    for (AVAudioSessionPortDescription *p in AVAudioSession.sharedInstance.currentRoute.outputs)
        if ([p.portType isEqualToString:AVAudioSessionPortHeadphones] ||
            [p.portType isEqualToString:AVAudioSessionPortBluetoothA2DP])
            return 1;
    return 0;
}

// --- Microphone meter: STUB, reports silence ---
void MicrophoneMeter_Initialise() {}
float MicrophoneMeter_GetMeterVolume() { return -96.0f; }
void MicrophoneMeter_Shutdown() {}

void SetStatusBarOrientation(int orientation) {}

// --- Movie player: STUB. Streams open and finish at once, so callers move on. ---
void UnityRenderEvent(int eventID) {}
void UnitySetGraphicsDevice(void *device, int deviceType, int eventType) {}
void *CreateContext() { return calloc(1, 16); }
void DestroyContext(void *c) { free(c); }
int OpenStream(void *c, const char *path, int offset, int size, int pot, int scan, int maxSkip) { return 1; }
void CloseStream(void *c) {}
int GetPicWidth(void *c) { return 16; }
int GetPicHeight(void *c) { return 16; }
int GetPicX(void *c) { return 0; }
int GetPicY(void *c) { return 0; }
int GetYStride(void *c) { return 16; }
int GetYHeight(void *c) { return 16; }
int GetUVStride(void *c) { return 8; }
int GetUVHeight(void *c) { return 8; }
int HasFinished(void *c) { return 1; }
double GetDecodedFrameTime(void *c) { return 1.0; }
double GetUploadedFrameTime(void *c) { return 1.0; }
double GetTargetDecodeFrameTime(void *c) { return 1.0; }
void SetTargetDisplayDecodeTime(void *c, double t) {}
double GetVideoFPS(void *c) { return 30.0; }
float GetAspectRatio(void *c) { return 1.0f; }
double Seek(void *c, double seconds, int waitKeyFrame) { return 0.0; }
double GetDuration(void *c) { return 1.0; }
void *GetNativeYHandle(void *c) { return NULL; }
void *GetNativeCrHandle(void *c) { return NULL; }
void *GetNativeCbHandle(void *c) { return NULL; }
void *GetNativeTextureContext(void *c) { return NULL; }
void SetPostProcessingLevel(void *c, int level) {}

// --- Apple store: never called. FurbyFreeStore.cs handles purchases, and nothing costs money. ---
int _storeKitPaymentsAvailable() { return 0; }
void _storeKitRequestProductData(const char *ids) {}
void _storeKitPurchaseProduct(const char *id) {}
void _storeKitRestoreTransactions() {}

// --- Localytics analytics: disabled, nothing is collected or sent ---
void _localyticsInit(const char *k) {}
void _localyticsSetCustomDimension(int d, const char *v) {}
void _localyticsStartSession() {}
void _localyticsSetCustomerName(const char *n) {}
void _localyticsSetCustomerId(const char *i) {}
void _localyticsSetCustomerEmail(const char *e) {}
void _localyticsSetValueForIdentifier(const char *i, const char *v) {}
void _localyticsTagEvent(const char *e) {}
void _localyticsTagEventWithAttributes(const char *e, const char *a) {}
void _localyticsTagEventWithAttributesAndReportAttributes(const char *e, const char *a, const char *r, double v) {}
void _localyticsTagScreen(const char *s) {}
}
