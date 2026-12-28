// UIScene lifecycle for Unity 2022. iOS 27 terminates apps built with its SDK that lack it.
// Unity expects UIApplicationDelegate callbacks, which UIKit stops sending once scenes are on,
// so the scene delegate passes them along.
#import <UIKit/UIKit.h>
#import "UnityAppController.h"

@interface UnityAppController (FurbyInit)
- (void)initUnityWithApplication:(UIApplication *)application;
@end

@interface FurbyAppController : UnityAppController
@end

@implementation FurbyAppController
// Unity creates its window here, which needs a connected scene. Before one exists, do nothing:
// applicationDidBecomeActive: calls this again.
- (void)initUnityWithApplication:(UIApplication *)application {
    for (UIScene *s in application.connectedScenes)
        if (s.activationState != UISceneActivationStateUnattached) {
            [super initUnityWithApplication:application];
            return;
        }
}
@end

IMPL_APP_CONTROLLER_SUBCLASS(FurbyAppController)

@interface FurbySceneDelegate : UIResponder <UIWindowSceneDelegate>
@end

@implementation FurbySceneDelegate
- (void)sceneDidBecomeActive:(UIScene *)scene {
    [GetAppController() applicationDidBecomeActive:UIApplication.sharedApplication];
}
- (void)sceneWillResignActive:(UIScene *)scene {
    [GetAppController() applicationWillResignActive:UIApplication.sharedApplication];
}
- (void)sceneDidEnterBackground:(UIScene *)scene {
    [GetAppController() applicationDidEnterBackground:UIApplication.sharedApplication];
}
- (void)sceneWillEnterForeground:(UIScene *)scene {
    [GetAppController() applicationWillEnterForeground:UIApplication.sharedApplication];
}
@end
