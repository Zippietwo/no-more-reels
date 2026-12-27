// A stand-in for an app that owns instagram.com, so that Safari shows its "Open in the ... app" banner. It does nothing itself.
#import <UIKit/UIKit.h>
@interface App : UIResponder <UIApplicationDelegate>
@property(strong, nonatomic) UIWindow *window;
@end
@implementation App
- (BOOL)application:(UIApplication *)a didFinishLaunchingWithOptions:(NSDictionary *)o {
  self.window = [[UIWindow alloc] initWithFrame:UIScreen.mainScreen.bounds];
  self.window.rootViewController = [UIViewController new];
  self.window.backgroundColor = UIColor.systemOrangeColor;
  [self.window makeKeyAndVisible];
  return YES;
}
@end
int main(int c, char **v) { @autoreleasepool { return UIApplicationMain(c, v, nil, @"App"); } }
