"""A local page to watch and control the agents: python -m network.dashboard"""

import json
import secrets
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

from network import console, control

TOKEN = secrets.token_hex(16)  # stops other web pages from pressing the buttons


def button(label, *command):
    return (
        f'<form method="post"><input type="hidden" name="token" value="{TOKEN}">'
        f'<input type="hidden" name="command" value="{escape(json.dumps(command))}">'
        f"<button>{escape(label)}</button></form>"
    )


def page():
    agents = (
        json.loads(control.STATE_FILE.read_text("utf-8")) if control.STATE_FILE.exists() else []
    )
    suspended = control.read_settings()["suspended"]
    rows = "".join(
        "<tr>"
        + "".join(
            f"<td>{escape(str(v))}</td>"
            for v in (
                a["name"],
                a["owner"],
                ", ".join(a["can"]),
                ", ".join(a["allowed"]),
                a["score"],
            )
        )
        + "<td>"
        + (
            button("Resume", "resume", a["name"])
            if a["name"] in suspended
            else button("Suspend", "suspend", a["name"])
        )
        + "</td></tr>"
        for a in agents
    )
    events = "".join(
        f"<li>{escape(e['time'][11:19])} <b>{escape(e['event'])}</b> "
        f"{escape(e['agent'])}: {escape(e['reason'])}</li>"
        for e in reversed(control.read_log()[-40:])
    )
    stopped = control.STOP_FILE.exists()
    return f"""<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="2">
<title>Agent network</title>
<style>body{{font-family:system-ui;max-width:60rem;margin:2rem auto;padding:0 1rem}}
td,th{{padding:.3rem .8rem;text-align:left}}form{{margin:0}}</style>
<h1>Agent network: {"STOPPED" if stopped else "running allowed"}</h1>
{button("Start again", "start") if stopped else button("STOP ALL AGENTS", "stop")}
<h2>Profiles</h2><table><tr><th>Agent<th>Owner<th>Can do<th>Allowed<th>Score<th></tr>{rows}</table>
<h2>What happened and why (newest first)</h2>
<p>Log {"intact" if control.log_is_intact() else "HAS BEEN EDITED"}</p><ul>{events}</ul>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = page().encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        form = parse_qs(self.rfile.read(length).decode())
        if form.get("token") != [TOKEN]:
            self.send_error(403)
            return
        console.main(json.loads(form["command"][0]))
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Open http://127.0.0.1:8000  (Ctrl+C to close)")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
