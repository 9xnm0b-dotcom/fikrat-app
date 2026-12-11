import os, sys

here = os.path.dirname(os.path.abspath(__file__))
if here not in sys.path:
    sys.path.insert(0, here)
os.chdir(here)

for mod_name in ("ui_lang", "ui_theme", "ui_icons", "ui_widgets", "ui_screens", "ui_chat", "local_store", "media_engine", "ord_engine", "bundle_fallback"):
    if mod_name in sys.modules:
        del sys.modules[mod_name]

import bundle_fallback
if __name__ == "__main__":
    bundle_fallback.FikratApp().run()
