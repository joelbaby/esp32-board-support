#include "runtime.h"
#ifdef WITH_DISPLAY_HOOK
extern "C" void board_display_recovery(OledDisplay*) {
 ++fake::recovered;fake::events.push_back(1);
}
#endif
#include "../boards/pocket-c3/pocket_c3.cc"
int main() {
 for (int error=0;error<=8;++error) {
  fake::failure=error;fake::provision=fake::toggles=fake::recovered=0;fake::events.clear();
  PocketC3Board board;
  assert(board.GetDisplay()->Present()==(error==0));
  assert(fake::long_ms==5000);
  Application::GetInstance().state=kDeviceStateStarting;fake::click();
  assert(fake::provision==1&&fake::toggles==0);
  Application::GetInstance().state=1;fake::click();
  assert(fake::toggles==1);
#ifdef WITH_DISPLAY_HOOK
  assert(fake::recovered==(error==0?1:0));
  assert(fake::events==(error==0?std::vector<int>{1,2}:std::vector<int>{2}));
#else
  assert(fake::recovered==0&&fake::events==std::vector<int>{2});
#endif
  fake::long_press();assert(fake::provision==2);
  board.GetAudioCodec();assert((fake::codec==std::vector<int>{24000,24000,2,1,3,8}));
 }
}
