"""Exercise the widget handshake in a synthetic host with Playwright."""
import json
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright


def exercise(page, result):
    page.set_content("""<iframe title="Chart" style="width:320px;height:750px"></iframe>
    <script>
    window.addEventListener('message', e => {
      if(e.data.method === 'ui/initialize')
        e.source.postMessage({jsonrpc:'2.0',id:1,result:{protocolVersion:e.data.params.protocolVersion}},'*');
      if(e.data.method === 'ui/notifications/initialized')
        e.source.postMessage({jsonrpc:'2.0',method:'ui/notifications/tool-result',
          params:{structuredContent:window.result}},'*');
    });
    </script>""")
    page.evaluate("([value, html]) => {window.result=value; document.querySelector('iframe').srcdoc=html}",
                  [result, Path("widget.html").read_text()])
    frame = page.frame_locator("iframe")
    frame.locator("li").first.wait_for(timeout=5000)
    assert frame.locator("li").count() == 9
    for side in ("Personality", "Design"):
        frame.get_by_text(side, exact=True).press("Enter")
        items = frame.locator("li").all_text_contents()
        assert len(items) == 13
        for body, point in result["activations"][side.lower()].items():
            assert any(item.startswith(body.replace("_", " ") + "Gate " + str(point["gate"]) +
                                       " · Line " + str(point["line"])) for item in items)


if __name__ == "__main__":
    import sys
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        exercise(browser.new_page(), json.load(sys.stdin))
        browser.close()
        print("Widget handshake, centres and both planetary lists passed")
