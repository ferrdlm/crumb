import json
from datetime import date, datetime, timedelta
from textual.app import App, ComposeResult
from textual.containers import Vertical, Horizontal
from textual.widgets import (
    Header, Footer, Static, Button,
    TabbedContent, TabPane, Input, DataTable, ProgressBar, Checkbox
)
from textual.screen import ModalScreen

JAR_FRAMES = {
    "recien alimentada": [
        """
  .-----------.
 (             )
  |           |
  |~~~~~~~~~~~|
  |  .     .  |
  '-----------'
""",
        """
  .-----------.
 (             )
  |           |
  |~~~~~~~~~~~|
  |     .   . |
  '-----------'
""",
    ],
    "subiendo": [
        """
  .-----------.
 (             )
  |~~~~~~~~~~~|
  |  o     .  |
  | .   o   . |
  '-----------'
""",
        """
  .-----------.
 (             )
  |~~~~~~~~~~~|
  |  .   o    |
  |   o   . o |
  '-----------'
""",
    ],
    "en pico": [
        """
  .-----------.
 (  o   o   o  )
  |~~~~~~~~~~~|
  |   *   o   |
  |  o  *  o  |
  '-----------'
""",
        """
  .-----------.
 (  *   o   *  )
  |~~~~~~~~~~~|
  |  o  *  o  |
  |   *   o   |
  '-----------'
""",
    ],
    "con hambre": [
        """
  .-----------.
 (             )
  |           |
  |           |
  |___~___~___|
  '-----------'
""",
        """
  .-----------.
 (             )
  |           |
  |           |
  |__~___~____|
  '-----------'
""",
    ],
}

CURVE_HEIGHTS = [
    0, 0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 3, 
    4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4,
    3, 3, 3, 2, 2, 2, 1, 1, 1,
]

SPLASH_LOGO = """
  ██████╗██████╗ ██╗   ██╗███╗   ███╗██████╗
 ██╔════╝██╔══██╗██║   ██║████╗ ████║██╔══██╗
 ██║     ██████╔╝██║   ██║██╔████╔██║██████╔╝
 ██║     ██╔══██╗██║   ██║██║╚██╔╝██║██╔══██╗
 ╚██████╗██║  ██║╚██████╔╝██║ ╚═╝ ██║██████╔╝
  ╚═════╝╚═╝  ╚═╝ ╚═════╝ ╚═╝     ╚═╝╚═════╝
"""

BIG_DIGITS = {
    "0": ["███", "█ █", "█ █", "█ █", "███"],
    "1": ["  █", "  █", "  █", "  █", "  █"],
    "2": ["███", "  █", "███", "█  ", "███"],
    "3": ["███", "  █", "███", "  █", "███"],
    "4": ["█ █", "█ █", "███", "  █", "  █"],
    "5": ["███", "█  ", "███", "  █", "███"],
    "6": ["███", "█  ", "███", "█ █", "███"],
    "7": ["███", "  █", "  █", "  █", "  █"],
    "8": ["███", "█ █", "███", "█ █", "███"],
    "9": ["███", "█ █", "███", "  █", "███"],
    ":": [" ", "█", " ", "█", " "],
}

def render_big_time(text: str) -> str:
    rows = []
    for i in range(5):
        rows.append("  ".join(BIG_DIGITS[ch][i] for ch in text))
    return "\n".join(rows)

class SplashScreen(ModalScreen):
    def compose(self) -> ComposeResult:
        with Vertical(id="splash_box"):
            yield Static(SPLASH_LOGO, id="splash_logo")
            yield Static("sourdough tracker - for crumb lovers", id="splash_sub", classes="muted")
            yield Static("●  ●  ●", id="splash_dots", classes="muted")

    def on_mount(self) -> None:
        self.set_timer(3, self.close_splash)

    def close_splash(self) -> None:
        if self.is_current:
            self.dismiss()

    def on_key(self) -> None:
        self.close_splash()

    def on_click(self) -> None:
        self.close_splash()

class HelpModal(ModalScreen):
    BINDINGS = [("escape", "app.pop_screen", "cerrar"), ("q", "app.pop_screen", "cerrar")]

    def compose(self) -> ComposeResult:
        with Vertical(id="help_modal"):
            yield Static("crumb - atajos & guía de toffee", classes= "title")
            yield Static(
                "1 → toffee (dashboard & estado en vivo)\n"
                "2 → log (historial, usa flechas + 'd' para borrar)\n"
                "3 → recetas (lista, calculadora & agregar)\n"
                "4 → timers (stretch & folds + frío)\n"
                "? → abrir / cerrar esta ayuda\n"
                "q → salir de crumb",
                classes="muted",
            )
            yield Static("\nestados de la masa madre", classes="title")
            yield Static(
                "• recien alimentada  (<2h)\n"
                "• subiendo           (2h - 5h)\n"
                "• en pico            (5h - 10h, ideal para hornear)\n"
                "• con hambre         (> 10h)",
                classes="muted",
            )
            yield Button("cerrar (esc)", id="close_help_btn")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "close_help_btn":
            self.app.pop_screen()

class CrumbApp(App):
    TITLE = "crumb"
    SUB_TITLE = "sourdough tracker"
    CSS_PATH = "crumb.tcss"
    BINDINGS = [
        ("q", "quit", "salir"),
        ("1", "tab('toffee')", "toffee"),
        ("2", "tab('log')", "log"),
        ("3", "tab('recetas')", "recetas"),
        ("4", "tab('timers')", "timers"), 
        ("d", "delete_feeding", "borrar_log"),
        ("?", "help", "ayuda"),
        ("t", "toggle_dark", "tema"),
    ]

    def load_data(self) -> dict:
        with open("data.json", "r") as f:
            return json.load(f)

    def save_data(self, data: dict) -> None:
        with open("data.json", "w") as f:
            json.dump(data, f, indent=2)

    def compose(self) -> ComposeResult:
        self.data = self.load_data()
        s = self.data["starter"]
        born = date.fromisoformat(s["created"])
        age_days = (date.today() - born).days

        yield Header(show_clock=True)

        with TabbedContent(initial="toffee"):

            with TabPane("toffee", id="toffee"):
                with Vertical(id="toffee_wrap"):
                    with Horizontal(id="toffee_layout"):
                        with Vertical(id="jar_panel"):
                            yield Static("toffee", classes="title")
                            yield Static("", id="jar_art")
                            yield Static("", id="state_badge")
                            yield Static("", id="peak_bar", classes="muted")
                            yield Static("", id="streak_lbl", classes="muted")
                        with Vertical(id="info_panel"):
                            yield Static(f"crumb - {s['name']}", classes="title")
                            yield Static(f"edad: {age_days} días | estado: {s['status']}", id="status_lbl")
                            yield Static(f"harina: {s['flour']}", classes="muted")
                            yield Static(f"último feeding: {s['last_fed']}", id="last_fed_lbl", classes="muted")
                            yield Input(placeholder="ratio (ej. 1:2:2)", id="ratio_input")
                            yield Input(placeholder="notas (opcional)", id="notes_input")
                            yield Button("registrar feeding", id="feed_btn")
                    with Vertical(id="curve_panel"):
                        yield Static("curva de fermentación (12h en vivo)", classes="title")
                        with Horizontal(id="curve_row"):
                            yield Static("", id="curve_art")
                            yield Static("", id="curve_stats", classes="muted")
            
            with TabPane("log", id="log"):
                with Vertical(id="card"):
                    yield Static("historial de feedings", classes="title")
                    yield Static("", id="log_stats", classes="muted")
                    yield DataTable(id="log_table")
                    yield Button("exportar log (.md)", id="export_log_btn")
                    yield Static("tip: mueve con flechas y presiona 'd' para borrar la fila.", classes="muted")

            with TabPane("recetas", id="recetas"):
                with Vertical(id="card"):
                    yield Static("recetario & calculadora", classes="title")
                    yield Static("", id= "recipes_list", classes="muted")
                    yield Static("\ncalculadora (baker's %)", classes="title")
                    yield Input(placeholder="harina en gramos (ej. 500)", id="flour_input")
                    yield Input(placeholder="% hidratación (ej. 78)", id="hydration_input")
                    yield Button("calcular receta", id="calc_btn")
                    with Horizontal(classes="btn_row"):
                        yield Button("0.5x", id="mult_half_btn")
                        yield Button("1x", id="mult_1_btn")
                        yield Button("2x", id="mult_2_btn")
                    yield Static("", id="calc_result")
                    yield Static("\nagregar receta nueva", classes="title")
                    yield Input(placeholder="nombre (ej. bagels de masa madre)", id="rec_name_input")
                    yield Input(placeholder="harina g (ej. 500)", id="rec_flour_input")
                    yield Input(placeholder="agua ml (ej. 280)", id="rec_water_input")
                    yield Button("guardar receta", id="save_rec_btn")

            with TabPane("timers", id="timers"):
                with Vertical(id="card"):
                    yield Static("timers de fermentación (stretch & folds)", classes="title")
                    yield Static("● ○ ○ ○", id="round_dots")
                    yield Static("ronda 1 de 4 | estado: listo", id="round_lbl", classes="muted")
                    yield Static(render_big_time("30:00"), id="timer_display")
                    yield ProgressBar(total=1800, show_eta=False, id="timer_bar")
                    with Horizontal(classes="btn_row"):
                        yield Button("15m", id="dur_15_btn")
                        yield Button("30m", id="dur_30_btn")
                        yield Button("45m", id="dur_45_btn")
                    with Horizontal(classes="btn_row"):
                        yield Button("iniciar", id="timer_toggle_btn")
                        yield Button("siguiente ronda", id="timer_next_btn")
                        yield Button("reiniciar", id="timer_reset_btn")
                    yield Static("\nfermentación en frío (refri)", classes="title")
                    yield Input(placeholder="hora en que entró al refri (ej. 22:30)", id="cold_start_input")
                    yield Button("calcular horas en frío", id="cold_calc_btn")
                    yield Static("", id="cold_result", classes="muted")
                    yield Static("\nchecklist de horneado", classes="title")
                    yield Checkbox("1. autolisis (harina + agua)", id="step_1")
                    yield Checkbox("2. mezcla (sourdough + sal)", id="step_2")
                    yield Checkbox("3. stretch & folds (4 rondas)", id="step_3")
                    yield Checkbox("4. formado & fermentación en frío", id="step_4")
                    yield Checkbox("5. precalentar horno & hornear", id="step_5")
                    yield Button("reiniciar checklist", id="reset_steps_btn")

        yield Footer()

    def on_mount(self) -> None:
        self.timer_duration = 1800
        self.timer_seconds = self.timer_duration
        self.timer_running = False
        self.timer_round = 1
        self.set_interval(1, self.tick_timer)
        self.jar_frame = 0
        self.update_starter_status()
        self.set_interval(0.9, self.animate_jar)
        table = self.query_one("#log_table", DataTable)
        table.cursor_type = "row"
        table.add_columns("fecha", "ratio", "harina", "notas")
        self.refresh_log()
        self.refresh_recipes()
        saved_steps = self.data.get("checklist", {})
        for i in range (1, 6):
            cb = self.query_one(f"#step_{i}", Checkbox)
            cb.value = saved_steps.get(f"step_{i}", False)
        self.push_screen(SplashScreen())

    def get_starter_state(self) -> tuple[str, str]:
        last_str = self.data["starter"]["last_fed"]
        try:
            last_dt = datetime.strptime(last_str, "%Y-%m-%d %H:%M")
        except ValueError:
            return "en pico", "desconocido"

        diff = datetime.now() - last_dt
        total_mins = max(0, int(diff.total_seconds() // 60))
        hours, mins = divmod(total_mins, 60)
        ago_text = f"hace {hours}h {mins}m" if hours > 0 else f"hace {mins}m"

        if hours < 2:
            state = "recien alimentada"
        elif hours < 5:
            state = "subiendo"
        elif hours < 10:
            state = "en pico"
        else:
            state = "con hambre"
        return state, ago_text

    def update_starter_status(self) -> None:
        s = self.data["starter"]
        born = date.fromisoformat(s["created"])
        age_days = (date.today() - born).days
        state, ago_text = self.get_starter_state()

        frames = JAR_FRAMES[state]
        self.query_one("#jar_art", Static).update(frames[self.jar_frame % len(frames)])
        self.query_one("#status_lbl", Static).update(f"edad: {age_days} días | estado: {state}")
        self.query_one("#last_fed_lbl", Static).update(f"último feeding: {s['last_fed']} ({ago_text})")
        self.query_one("#state_badge", Static).update(f"● {state}")
        last_str = self.data["starter"]["last_fed"]
        try:
            last_dt = datetime.strptime(last_str, "%Y-%m-%d %H:%M")
            mins_passed = max(0, int((datetime.now() - last_dt).total_seconds() // 60))
        except ValueError:
            last_dt = None
            mins_passed = 0

        pct = min(100, int((mins_passed / 300) * 100)) # 300 min = 5h (pico)
        filled = pct // 10
        bar = "█" * filled + "░" * (10 - filled)
        self.query_one("#peak_bar", Static).update(f"pico: {bar} {pct}%")

        total_feeds = len(self.data.get("feedings", []))
        self.query_one("#streak_lbl", Static).update(f"feedings totales: {total_feeds}")

        if last_dt is None:
            peak_info = "sin fecha valida de feeding"
        elif mins_passed < 300:
            peak_dt = last_dt + timedelta(hours=5)
            rem_h, rem_m = divmod(300 - mins_passed, 60)
            peak_info = f"próximo pico: {peak_dt.strftime('%H:%M')} (en {rem_h}h {rem_m}m)"
        elif mins_passed < 600:
            end_dt = last_dt + timedelta(hours=10)
            peak_info = f"ventana ideal hasta ~{end_dt.strftime('%H:%M')}"
        else: 
            peak_info = "ya pasó el pico, te toca alimentar!"

        tips = {
            "recien alimentada": "dejala descansar tapada; apenas esta despertando.",
            "subiendo": "ya está activa! buen momento para preparar autólisis.",
            "en pico": "momento exacto para hacer bagels o focaccia simple.",
            "con hambre": "alimenta a toffee pronto (ej. 1:2:2 con harina 12-14%).",
        }
        self.query_one("#curve_art", Static).update(self.build_fermentation_curve(mins_passed))
        self.query_one("#curve_stats", Static).update(
            f"{peak_info}\n\ntip del momento:\n{tips[state]}"
        )

    def animate_jar(self) -> None:
        self.jar_frame += 1
        self.update_starter_status()

    def tick_timer(self) -> None:
        if not self.timer_running:
            return
        if self.timer_seconds > 0:
            self.timer_seconds -= 1
            mins, secs = divmod(self.timer_seconds, 60)
            self.query_one("#timer_display", Static).update(render_big_time(f"{mins:02d}:{secs:02d}"))
            self.query_one("#timer_bar", ProgressBar).progress = self.timer_duration - self.timer_seconds
        else:
            self.timer_running = False
            self.query_one("#timer_toggle_btn", Button).label = "iniciar"
            self.bell()
            self.notify(f"¡toca stretch & fold! (ronda {self.timer_round}/4 terminada) 🫧")

    def action_tab(self, tab_id: str) -> None:
        self.query_one(TabbedContent).active = tab_id
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "feed_btn":
            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            ratio = self.query_one("#ratio_input", Input).value.strip() or "1:2:2"
            notes = self.query_one("#notes_input", Input).value.strip() or "—"
            flour = self.data["starter"]["flour"]

            entry = {"date": now, "ratio": ratio, "flour": flour, "notes": notes}
            self.data.setdefault("feedings", []).insert(0, entry)
            self.data["starter"]["last_fed"] = now
            self.save_data(self.data)
            self.update_starter_status()

            self.query_one("#last_fed_lbl", Static).update(f"último feeding: {now}")
            table = self.query_one("#log_table", DataTable)
            table.clear()
            for f in self.data["feedings"]:
                table.add_row(f["date"], f["ratio"], f["flour"], f["notes"])

            self.query_one("#ratio_input", Input).value = ""
            self.query_one("#notes_input", Input).value = ""
            self.notify("toffee guardado en data.json! 🫧")

        elif event.button.id == "calc_btn":
            try:
                flour = float(self.query_one("#flour_input", Input).value.strip() or "500")
                hydration = float(self.query_one("#hydration_input", Input).value.strip() or "78")
            except ValueError:
                self.notify("pon solo números en harina e hidratación!")
                return
            water = round(flour *(hydration / 100))
            starter = round(flour * 0.20)
            salt = round(flour * 0.02)
            oil = round(flour * 0.03)
            total = round(flour + water + starter + salt + oil)

            result = (
                f"\nresultado para {round(flour)}g de harina ({hydration:g}% hidr.) :\n"
                f"  agua:        {water} ml\n"
                f"  masa madre:  {starter} g (20%)\n"
                f"  sal:         {salt} g (2%)\n"
                f"  aceite:      {oil} ml (3%)\n"
                f"  total:       {total} g"
            )
            self.query_one("#calc_result", Static).update(result)
            
        elif event.button.id == "timer_toggle_btn":
            self.timer_running = not self.timer_running
            btn = self.query_one("#timer_toggle_btn", Button)
            btn.label = "pausar" if self.timer_running else "iniciar"
            estado = "corriendo" if self.timer_running else "en pausa"
            self.query_one("#round_lbl", Static).update(f"ronda {self.timer_round} de 4 | estado: {estado}")

        elif event.button.id == "timer_next_btn":
            self.timer_running = False
            self.timer_round = self.timer_round + 1 if self.timer_round < 4 else 1
            self.timer_seconds = self.timer_duration
            mins = self.timer_duration // 60
            self.query_one("#timer_display", Static).update(render_big_time(f"{mins:02d}:00"))
            self.update_round_dots()
            self.query_one("#timer_bar", ProgressBar).progress = 0
            self.query_one("#timer_toggle_btn", Button).label = "iniciar"
            self.query_one("#round_lbl", Static).update(f"ronda {self.timer_round} de 4 | estado: listo")

        elif event.button.id == "timer_reset_btn":
            self.set_timer_duration(self.timer_duration // 60)

        elif event.button.id == "save_rec_btn":
            name = self.query_one("#rec_name_input", Input).value.strip()
            flour_str = self.query_one("#rec_flour_input", Input).value.strip()
            water_str = self.query_one("#rec_water_input", Input).value.strip()

            if not name or not flour_str or not water_str:
                self.notify("llena nombre, harina y agua para guardar la receta!")
                return

            try:
                flour_g = int(flour_str)
                water_ml = int(water_str)
            except ValueError:
                self.notify("harina y agua deben ser números enteros!")
                return

            new_recipe = {
                "name": name,
                "flour_g": flour_g,
                "water_ml": water_ml,
                "starter_g": round(flour_g * 0.20),
                "olive_oil_ml": round(flour_g * 0.03),
                "salt_g": round (flour_g * 0.02), 
            }
            self.data.setdefault("recipes", []).append(new_recipe)
            self.save_data(self.data)
            self.refresh_recipes()

            self.query_one("#rec_name_input", Input).value = ""
            self.query_one("#rec_flour_input", Input).value = ""
            self.query_one("#rec_water_input", Input).value = ""
            self.notify(f"receta '{name}' guardada en data.json! 🫧")

        elif event.button.id == "dur_15_btn":
            self.set_timer_duration(15)

        elif event.button.id == "dur_30_btn":
            self.set_timer_duration(30)

        elif event.button.id == "dur_45_btn":
            self.set_timer_duration(45)

        elif event.button.id == "cold_calc_btn":
            start_str = self.query_one("#cold_start_input", Input).value.strip()
            try:
                start_time = datetime.strptime(start_str, "%H:%M").time()
            except ValueError:
                self.notify("usa formato 24h HH:MM, ej. 22:30!")
                return

            now = datetime.now()
            start_dt = datetime.combine(now.date(), start_time)
            if start_dt > now:
                start_dt -= timedelta(days=1)

            diff_mins = int((now - start_dt).total_seconds() // 60)
            h, m = divmod(diff_mins, 60)
            tip = (
                "todavia le falta frio (ideal 12-24h)"
                if h < 12 
                else "lista para hornear!" if h <= 24
                else "lleva mucho tiempo en el refri!, revisa la tensión de la masa"
            )
            self.query_one("#cold_result", Static).update(f"lleva en el refri: {h}h {m}m - {tip}")

        elif event.button.id == "reset_steps_btn":
            for i in range(1, 6):
                self.query_one(f"#step_{i}", Checkbox).value = False
            self.data["checklist"] = {f"step_{i}": False for i in range(1, 6)}
            self.save_data(self.data)
            self.notify("checklist reiniciado para un nuevo horneado! 🫧")

        elif event.button.id in ("mult_half_btn", "mult_1_btn", "mult_2_btn"):
            mult = 0.5 if event.button.id == "mult_half_btn" else 2.0 if event.button.id == "mult_2_btn" else 1.0
            try:
                base_flour = float(self.query_one("#flour_input", Input).value.strip() or "500")
                hydration = float(self.query_one("#hydration_input", Input).value.strip() or "78")
            except ValueError:
                self.notify("pon solo números en harina e hidratación!")
                return
            flour = base_flour * mult
            water = round(flour *(hydration / 100))
            starter = round(flour * 0.20)
            salt = round(flour * 0.02)
            oil = round(flour * 0.03)
            total = round(flour + water + starter + salt +oil)
            self.query_one("#calc_result", Static).update(
                f"\nresultado {mult:g}x para {round(flour)}g de harina ({hydration:g}% hidr.):\n"
                f"  agua:        {water} ml\n"
                f"  masa madre:  {starter} g (20%)\n"
                f"  sal:         {salt} g (2%)\n"
                f"  aceite:      {oil} ml (3%)\n"
                f"  total:       {total} g"
            )

        elif event.button.id == "export_log_btn":
            feedings = self.data.get("feedings", [])
            lines = [
                "# historial de feedings",
                "",
                "| fecha | ratio | harina | notas |",
                "| --- | --- | --- | --- |",
            ]
            for f in feedings:
                lines.append(f"| {f['date']} | {f['ratio']} | {f['flour']} | {f['notes']} |")
            with open("toffee_log.md", "w") as out:
                out.write("\n".join(lines) + "\n")
            self.notify("exportado a toffee_log.md! 🫧")


    def refresh_log(self) -> None:
        table = self.query_one("#log_table", DataTable)
        table.clear()
        feedings = self.data.get("feedings", [])
        for f in feedings:
            table.add_row(f["date"], f["ratio"], f["flour"], f["notes"])
        
        total = len(feedings)
        last_ratio = feedings[0]["ratio"] if feedings else "-"
        self.query_one("#log_stats", Static).update(
            f"total de feedings: {total} | ultimo ratio: {last_ratio}"
        )

    def action_delete_feeding(self) -> None:
        if self.query_one(TabbedContent).active != "log":
            return
        table = self.query_one("#log_table", DataTable)
        feedings = self.data.get("feedings", [])
        if not feedings:
            return

        row_idx = table.cursor_row
        if 0 <= row_idx < len(feedings):
            removed = feedings.pop(row_idx)
            if feedings:
                self.data["starter"]["last_fed"] = feedings[0]["date"]
            self.save_data(self.data)
            self.refresh_log()
            self.update_starter_status()
            self.notify(f"borrado feeding del {removed['date']} 🫧")

    def refresh_recipes(self) -> None:
        recipes = self.data.get("recipes", [])
        if not recipes:
            text = "aún no hay recetas guardadas."
        else:
            lines = [
                f"• {r['name']} - {r['flour_g']}g harina, {r['water_ml']}ml agua"
                for r in recipes
            ]
            text = "\n".join(lines)
        self.query_one("#recipes_list", Static).update(text)

    def set_timer_duration(self, minutes: int) -> None:
        self.timer_running = False
        self.timer_duration = minutes * 60
        self.timer_seconds = self.timer_duration
        bar = self.query_one("#timer_bar", ProgressBar)
        bar.total = self.timer_duration
        bar.progress = 0
        self.query_one("#timer_display", Static).update(render_big_time(f"{minutes:02d}:00"))
        self.query_one("#timer_toggle_btn", Button).label = "iniciar"
        self.query_one("#round_lbl", Static).update(
            f"ronda {self.timer_round} de 4 | estado: listo ({minutes}m)"
        )

    def action_help(self) -> None:
        self.push_screen(HelpModal())

    def on_checkbox_changed(self, event: Checkbox.Changed) -> None:
        if not event.checkbox.id or not event.checkbox.id.startswith("step_"):
            return
        self.data.setdefault("checklist", {})[event.checkbox.id] = event.value
        self.save_data(self.data)

    def build_fermentation_curve(self, mins_passed: int) -> str:
        marker_x = min(36, int(mins_passed // 20))
        rows = []
        for y in range(4, -1, -1):
            label = "pico | " if y == 4 else "base | " if y == 0 else "     | "
            chars = []
            for x in range(37):
                h = CURVE_HEIGHTS[x]
                if x == marker_x and y == h:
                    chars.append("●")
                elif y == h:
                    chars.append("━" if x < marker_x else "·")
                elif y < h and x <= marker_x:
                    chars.append("░")
                else:
                    chars.append(" ")
            rows.append(label + "".join(chars))
        rows.append("     └" + "─" * 37)
        rows.append("       0h    2h    4h    6h    8h    10h   12h")
        return "\n".join(rows)

    def action_toggle_dark(self) -> None:
        self.screen.toggle_class("night")
        modo = "espresso nocturno" if self.screen.has_class("night") else "crema editorial"
        self.notify(f"tema cambiado a {modo} 🫧")

    def update_round_dots(self) -> None:
        dots = " ".join("●" if i <= self.timer_round else "○" for i in range(1, 5))
        self.query_one("#round_dots", Static).update(dots)

if __name__ == "__main__":
    CrumbApp().run()

