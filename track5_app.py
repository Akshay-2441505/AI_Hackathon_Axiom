import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import numpy as np
import gradio as gr

import os

import track5_search as t5
from theme import CUSTOM_CSS, FONT_LINKS, BG, PANEL, PANEL_2, LINE, INK, MUTED, AMBER, VIOLET, OK, DANGER

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
DEMO_VIDEO_PATH = os.path.join(ASSETS_DIR, "rescue_demo.mp4")

# ---------------- grid rendering ----------------

FREE_C, WALL_C, DANGER_C, EXPLORED_C, PATH_C, START_C, VICTIM_C, ROBOT_C, HAZARD_C = range(9)

CMAP_PLAN = mcolors.ListedColormap([
    PANEL,       # free
    "#05060A",   # wall
    "#4A3010",   # danger zone fill
    "#2E2A4A",   # explored (violet tint)
    OK,          # path
    VIOLET,      # start
    AMBER,       # victim
])

CMAP_EXEC = mcolors.ListedColormap([
    PANEL, "#05060A", "#4A3010", "#2E2A4A", OK, VIOLET, AMBER,
    "#4DE0E6",   # robot marker (cyan)
    DANGER,      # dropped hazard
])


def base_grid_array(grid=None):
    grid = grid if grid is not None else t5.GRID
    arr = np.zeros((t5.N_ROWS, t5.N_COLS), dtype=int)
    for r in range(t5.N_ROWS):
        for c in range(t5.N_COLS):
            cell = grid[r][c]
            if cell == t5.WALL:
                arr[r, c] = WALL_C
            elif cell == t5.DANGER:
                arr[r, c] = DANGER_C
            else:
                arr[r, c] = FREE_C
    return arr


def _new_fig():
    # Every scrub tick / Play frame / hazard drop calls this. Without closing
    # prior figures, matplotlib keeps every one alive in its global figure
    # registry forever - an unbounded memory leak that crashes small
    # (e.g. 512MB free-tier) containers after a few minutes of use.
    plt.close("all")
    plt.rcParams["text.color"] = INK
    fig, ax = plt.subplots(figsize=(6.4, 5.0))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xticks(np.arange(-0.5, t5.N_COLS, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, t5.N_ROWS, 1), minor=True)
    ax.grid(which="minor", color=LINE, linewidth=0.6)
    for spine in ax.spines.values():
        spine.set_visible(False)
    return fig, ax


def render_plan_frame(step_idx, steps, path):
    arr = base_grid_array()
    is_final_step = False
    if steps:
        step_idx = max(0, min(step_idx, len(steps) - 1))
        expanded = steps[step_idx]["expanded"]
        for (r, c) in expanded:
            if (r, c) not in (t5.START_POS, t5.VICTIM_POS):
                arr[r, c] = EXPLORED_C
        is_final_step = step_idx == len(steps) - 1
        if is_final_step and path:
            for (r, c) in path:
                if (r, c) not in (t5.START_POS, t5.VICTIM_POS):
                    arr[r, c] = PATH_C

    sr, sc = t5.START_POS
    vr, vc = t5.VICTIM_POS
    arr[sr, sc] = START_C
    arr[vr, vc] = VICTIM_C

    fig, ax = _new_fig()
    ax.imshow(arr, cmap=CMAP_PLAN, vmin=0, vmax=6)
    fig.tight_layout()
    return fig, is_final_step


def render_exec_frame(path, hazards, robot_pos, grid=None):
    arr = base_grid_array(grid)
    for (r, c) in path:
        if (r, c) not in (t5.START_POS, t5.VICTIM_POS):
            arr[r, c] = PATH_C
    for (r, c) in hazards:
        arr[r, c] = HAZARD_C

    sr, sc = t5.START_POS
    vr, vc = t5.VICTIM_POS
    arr[sr, sc] = START_C
    arr[vr, vc] = VICTIM_C

    if path and 0 <= robot_pos < len(path):
        rr, rc = path[robot_pos]
        if (rr, rc) not in (t5.START_POS, t5.VICTIM_POS):
            arr[rr, rc] = ROBOT_C

    fig, ax = _new_fig()
    ax.imshow(arr, cmap=CMAP_EXEC, vmin=0, vmax=8)
    fig.tight_layout()
    return fig


# ---------------- HTML fragments ----------------

def topbar_html(status="idle", status_text="IDLE"):
    return f"""
    <div class="ax-topbar">
      <div class="ax-brand">
        <span class="ax-wordmark">AXIOM</span>
        <span class="ax-agentname">Search &amp; Rescue Agent &middot; Informed Search (A*)</span>
      </div>
      <span class="ax-pill {status}">{status_text}</span>
    </div>
    """


def kpi_html(path_len="—", cost="—", expanded="—", steps_total="—"):
    return f"""
    <div class="ax-kpi-strip">
      <div class="ax-kpi"><div class="ax-kpi-label">Path Cost</div><div class="ax-kpi-value amber">{cost}</div></div>
      <div class="ax-kpi"><div class="ax-kpi-label">Path Length</div><div class="ax-kpi-value">{path_len}</div></div>
      <div class="ax-kpi"><div class="ax-kpi-label">Nodes Expanded</div><div class="ax-kpi-value violet">{expanded}</div></div>
      <div class="ax-kpi"><div class="ax-kpi-label">Total Steps</div><div class="ax-kpi-value">{steps_total}</div></div>
    </div>
    """


def console_html(steps, step_idx, path, cost, is_final):
    if not steps:
        return f"""
        <div class="ax-console">
          <div class="ax-console-title">Reasoning Console &middot; A* Expansion Trace</div>
          <span class="ax-line info">Awaiting search... press "Run A* Search" to begin.</span>
        </div>
        """
    lines_html = ""
    for i in range(step_idx + 1):
        s = steps[i]
        r, c = s["current"]
        cls = "current" if i == step_idx else "info"
        lines_html += f'<span class="ax-line {cls}">expand&nbsp;({r:>2},{c:>2})&nbsp;&nbsp;g={s["g"]:<3} h={s["h"]:<3} f={s["f"]:<3}</span>'
    if is_final:
        if path:
            lines_html += f'<span class="ax-line ok">&#10003; goal reached &mdash; cost={cost}, path length={len(path)}</span>'
        else:
            lines_html += '<span class="ax-line fail">&#10007; no path found to victim</span>'
    cursor = "" if is_final else '<span class="ax-cursor"></span>'
    return f"""
    <div class="ax-console">
      <div class="ax-console-title">Reasoning Console &middot; A* Expansion Trace</div>
      {lines_html}{cursor}
    </div>
    """


def robot_status_html(path, robot_pos):
    if not path:
        return (
            '<div class="ax-kpi-strip">'
            '<div class="ax-kpi"><div class="ax-kpi-label">Robot Position</div><div class="ax-kpi-value">—</div></div>'
            '<div class="ax-kpi"><div class="ax-kpi-label">Progress</div><div class="ax-kpi-value">—</div></div>'
            '<div class="ax-kpi"><div class="ax-kpi-label">Status</div><div class="ax-kpi-value">NO PLAN</div></div>'
            '</div>'
        )
    r, c = path[robot_pos]
    total = len(path) - 1
    at_goal = robot_pos >= total
    return f"""
    <div class="ax-kpi-strip">
      <div class="ax-kpi"><div class="ax-kpi-label">Robot Position</div><div class="ax-kpi-value violet">({r},{c})</div></div>
      <div class="ax-kpi"><div class="ax-kpi-label">Progress</div><div class="ax-kpi-value">{robot_pos} / {total}</div></div>
      <div class="ax-kpi"><div class="ax-kpi-label">Status</div><div class="ax-kpi-value {'ok' if at_goal else 'amber'}">{'ARRIVED' if at_goal else 'EN ROUTE'}</div></div>
    </div>
    """


def exec_log_html(lines):
    if not lines:
        inner = '<span class="ax-line info">No events yet — run a search, then advance the robot or drop a hazard.</span>'
    else:
        cls_map = []
        for l in lines:
            if l.startswith("✓"):
                cls_map.append("ok")
            elif l.startswith("✗"):
                cls_map.append("fail")
            elif l.startswith("⚠"):
                cls_map.append("rule")
            else:
                cls_map.append("info")
        inner = "".join(f'<span class="ax-line {c}">{l}</span>' for l, c in zip(lines, cls_map))
    return f"""
    <div class="ax-console" style="height:190px">
      <div class="ax-console-title">Execution Log &middot; Replanning</div>
      {inner}
    </div>
    """


# ---------------- plan callbacks ----------------

def run_search(risk_mult):
    risk_mult = int(risk_mult)
    path, cost, order, steps = t5.run_astar(danger_multiplier=risk_mult)
    n_steps = len(steps)
    fig, is_final = render_plan_frame(n_steps - 1, steps, path)
    top = topbar_html("ok" if path else "fail", "ARRIVED" if path else "NO PATH")
    kpis = kpi_html(len(path) if path else "—", cost if cost is not None else "—", len(order), n_steps)
    console = console_html(steps, n_steps - 1, path, cost, True)
    slider_update = gr.update(minimum=1, maximum=max(n_steps, 1), value=n_steps, step=1)

    exec_fig = render_exec_frame(path, [], 0)
    log_lines = [f"Plan loaded — {len(path)} cells, cost {cost}, risk aversion ×{risk_mult}."] if path else \
        [f"No path exists at risk aversion ×{risk_mult}."]
    exec_log = exec_log_html(log_lines)
    robot_status = robot_status_html(path, 0)

    return (steps, path, cost, risk_mult, t5.GRID, 0, [], log_lines,
            slider_update, top, kpis, console, fig, exec_fig, exec_log, robot_status)


def scrub(step_value, steps, path, cost):
    if not steps:
        fig, _ = render_plan_frame(0, [], [])
        return fig, topbar_html(), console_html([], 0, [], None, False)
    step_idx = int(step_value) - 1
    fig, is_final = render_plan_frame(step_idx, steps, path)
    status = "busy" if not is_final else ("ok" if path else "fail")
    status_text = "SEARCHING" if not is_final else ("ARRIVED" if path else "NO PATH")
    top = topbar_html(status, status_text)
    console = console_html(steps, step_idx, path, cost, is_final)
    return fig, top, console


def step_delta(delta, step_value, steps):
    if not steps:
        return gr.update()
    new_val = max(1, min(len(steps), int(step_value) + delta))
    return gr.update(value=new_val)


def toggle_play(playing, step_value, steps):
    if not steps:
        return False, gr.update(), gr.update(active=False), gr.update()
    new_playing = not playing
    slider_update = gr.update()
    if new_playing and int(step_value) >= len(steps):
        # Already at the end - loop back to the start so Play has somewhere to go.
        slider_update = gr.update(value=1)
    return (new_playing, gr.update(value="Pause" if new_playing else "Play"),
            gr.update(active=new_playing), slider_update)


def advance_tick(step_value, steps):
    if not steps:
        return gr.update(), gr.update(active=False), False, gr.update()
    max_step = len(steps)
    new_val = int(step_value) + 1
    if new_val >= max_step:
        return gr.update(value=max_step), gr.update(active=False), False, gr.update(value="Play")
    return gr.update(value=new_val), gr.update(), True, gr.update()


# Intervals include slack above the raw render+network cost so that a slow
# tick on a resource-constrained host (e.g. a free-tier CPU) is more likely
# to still land within the interval instead of reading as a visible pause.
SPEED_MAP = {"Slow": 0.9, "Normal": 0.5, "Fast": 0.25}


def set_speed(label):
    return gr.update(value=SPEED_MAP.get(label, 0.35))


# ---------------- execute / replan callbacks ----------------

def advance_robot(path, robot_pos, hazards, grid, log_lines):
    log_lines = list(log_lines)
    if not path:
        log_lines.append("No active plan — run A* Search first.")
        return (robot_pos, log_lines, render_exec_frame([], hazards, 0, grid),
                exec_log_html(log_lines), robot_status_html([], 0))
    new_pos = min(robot_pos + 1, len(path) - 1)
    if new_pos == robot_pos:
        log_lines.append("Robot has already reached the victim.")
    else:
        r, c = path[new_pos]
        log_lines.append(f"Robot advanced to ({r},{c}).")
    fig = render_exec_frame(path, hazards, new_pos, grid)
    return new_pos, log_lines, fig, exec_log_html(log_lines), robot_status_html(path, new_pos)


def drop_hazard(row, col, path, robot_pos, hazards, risk_mult, log_lines):
    log_lines = list(log_lines)
    hazards = list(hazards)

    if not path:
        log_lines.append("No active plan — run A* Search first.")
        return (path, robot_pos, hazards, t5.GRID, log_lines, render_exec_frame([], hazards, 0),
                exec_log_html(log_lines), robot_status_html([], 0))

    try:
        row, col = int(row), int(col)
    except (TypeError, ValueError):
        log_lines.append("Enter a valid row and column for the hazard.")
        return (path, robot_pos, hazards, t5.with_extra_walls(t5.GRID, hazards), log_lines,
                render_exec_frame(path, hazards, robot_pos), exec_log_html(log_lines),
                robot_status_html(path, robot_pos))

    current_pos = path[robot_pos]

    if not (0 <= row < t5.N_ROWS and 0 <= col < t5.N_COLS):
        log_lines.append(f"({row},{col}) is outside the grid — ignored.")
    elif (row, col) in (t5.START_POS, t5.VICTIM_POS):
        log_lines.append("Cannot place a hazard on the start or victim cell.")
    elif (row, col) == current_pos:
        log_lines.append("Cannot place a hazard on the robot's current cell.")
    elif (row, col) in hazards:
        log_lines.append(f"({row},{col}) is already marked as a hazard.")
    else:
        hazards = hazards + [(row, col)]
        new_grid = t5.with_extra_walls(t5.GRID, hazards)
        remaining = path[robot_pos:]
        if (row, col) in remaining:
            log_lines.append(f"⚠ Hazard detected at ({row},{col}) — blocks the planned route. "
                              f"Replanning from ({current_pos[0]},{current_pos[1]})...")
            new_suffix, _, _, _ = t5.run_astar(start=current_pos, goal=t5.VICTIM_POS,
                                                grid=new_grid, danger_multiplier=risk_mult)
            if new_suffix:
                combined_path = path[:robot_pos] + new_suffix
                total_cost = t5.path_cost(combined_path, new_grid, risk_mult)
                log_lines.append(f"✓ New route found — {len(new_suffix)} cells from current position, "
                                  f"total cost {total_cost}.")
                path = combined_path
            else:
                log_lines.append("✗ No alternative route exists from the current position — mission aborted.")
        else:
            log_lines.append(f"Hazard noted at ({row},{col}) — outside the remaining route, no replan needed.")
        grid_result = new_grid
        fig = render_exec_frame(path, hazards, robot_pos, grid_result)
        return (path, robot_pos, hazards, grid_result, log_lines, fig, exec_log_html(log_lines),
                robot_status_html(path, robot_pos))

    grid_result = t5.with_extra_walls(t5.GRID, hazards)
    fig = render_exec_frame(path, hazards, robot_pos, grid_result)
    return (path, robot_pos, hazards, grid_result, log_lines, fig, exec_log_html(log_lines),
            robot_status_html(path, robot_pos))


def build_demo():
    with gr.Blocks(title="AXIOM · Search & Rescue Agent") as demo:
        steps_state = gr.State([])
        path_state = gr.State([])
        cost_state = gr.State(None)
        risk_state = gr.State(5)
        grid_state = gr.State(t5.GRID)
        robot_pos_state = gr.State(0)
        hazards_state = gr.State([])
        exec_log_state = gr.State([])
        playing_state = gr.State(False)

        top_html = gr.HTML(topbar_html())

        gr.HTML(
            '<div class="ax-stepper amber">'
            '<div class="step"><span class="n">01</span><div class="txt">'
            '<span class="label">Set risk &amp; run</span><span class="sub">A* SEARCH</span></div></div>'
            '<div class="step"><span class="n">02</span><div class="txt">'
            '<span class="label">Watch it think</span><span class="sub">PLAY / SCRUB</span></div></div>'
            '<div class="step"><span class="n">03</span><div class="txt">'
            '<span class="label">Replan live</span><span class="sub">DROP A HAZARD</span></div></div>'
            '</div>'
        )

        if os.path.exists(DEMO_VIDEO_PATH):
            gr.HTML(
                '<div class="ax-live-tile">'
                '<video autoplay muted loop playsinline preload="auto">'
                '<source src="/assets/rescue_demo.mp4" type="video/mp4"></video>'
                '<div class="ax-live-badge"><span class="ax-live-dot"></span>LIVE REFERENCE</div>'
                '</div>'
            )

        with gr.Row():
            with gr.Column(scale=6):
                gr.HTML(
                    '<div class="ax-panel"><div class="ax-section-title">Building Grid &middot; Plan</div>'
                    '<div class="ax-section-sub">Violet = robot start &middot; Amber = trapped victim &middot; '
                    'Dark amber lane = danger zone &middot; Green = optimal path</div></div>'
                )
                plot = gr.Plot(show_label=False)
                kpi_box = gr.HTML(kpi_html())
                risk_slider = gr.Slider(
                    minimum=1, maximum=10, step=1, value=5,
                    label="Risk aversion (danger-zone cost multiplier) — higher = safer, possibly longer path",
                )
                with gr.Row():
                    run_btn = gr.Button("Run A* Search", elem_classes=["ax-btn-amber"])
                    restart_btn = gr.Button("Restart", elem_classes=["ax-btn-violet"])
                with gr.Row():
                    step_back_btn = gr.Button("◀ Step")
                    play_btn = gr.Button("Play")
                    step_fwd_btn = gr.Button("Step ▶")
                    speed_dd = gr.Dropdown(choices=["Slow", "Normal", "Fast"], value="Normal", label="Speed", scale=1)
                slider = gr.Slider(label="Scrub expansion step", minimum=1, maximum=1, step=1, value=1)

            with gr.Column(scale=4):
                console_box = gr.HTML(console_html([], 0, [], None, False))

        gr.HTML(
            '<div class="ax-panel" style="margin-top:18px"><div class="ax-section-title">Execute &amp; Replan</div>'
            '<div class="ax-section-sub">Drive the route, not just view it. Cyan = robot &middot; Red = hazard.</div></div>'
        )
        with gr.Row():
            with gr.Column(scale=6):
                exec_plot = gr.Plot(show_label=False)
                robot_status_box = gr.HTML(robot_status_html([], 0))
                with gr.Row():
                    advance_btn = gr.Button("Advance Robot ▶", elem_classes=["ax-btn-violet"])
                with gr.Row():
                    hazard_row = gr.Number(label="Hazard row (0-9)", precision=0, value=0)
                    hazard_col = gr.Number(label="Hazard col (0-9)", precision=0, value=0)
                    hazard_btn = gr.Button("Drop Hazard & Replan", elem_classes=["ax-btn-amber"])
            with gr.Column(scale=4):
                exec_log_box = gr.HTML(exec_log_html([]))

        timer = gr.Timer(SPEED_MAP["Normal"], active=False)

        run_btn.click(
            run_search, inputs=[risk_slider],
            outputs=[steps_state, path_state, cost_state, risk_state, grid_state, robot_pos_state,
                     hazards_state, exec_log_state,
                     slider, top_html, kpi_box, console_box, plot, exec_plot, exec_log_box, robot_status_box],
            show_progress="minimal",
        )
        restart_btn.click(
            lambda: (gr.update(value=1), False, gr.update(value="Play"), gr.update(active=False)),
            inputs=None, outputs=[slider, playing_state, play_btn, timer],
            show_progress="hidden",
        )
        slider.change(scrub, inputs=[slider, steps_state, path_state, cost_state], outputs=[plot, top_html, console_box],
                       show_progress="hidden")
        step_back_btn.click(lambda v, s: step_delta(-1, v, s), inputs=[slider, steps_state], outputs=slider,
                             show_progress="hidden")
        step_fwd_btn.click(lambda v, s: step_delta(1, v, s), inputs=[slider, steps_state], outputs=slider,
                            show_progress="hidden")
        play_btn.click(toggle_play, inputs=[playing_state, slider, steps_state],
                        outputs=[playing_state, play_btn, timer, slider],
                        show_progress="hidden")
        timer.tick(advance_tick, inputs=[slider, steps_state], outputs=[slider, timer, playing_state, play_btn],
                   show_progress="hidden")
        speed_dd.change(set_speed, inputs=speed_dd, outputs=timer, show_progress="hidden")

        advance_btn.click(
            advance_robot, inputs=[path_state, robot_pos_state, hazards_state, grid_state, exec_log_state],
            outputs=[robot_pos_state, exec_log_state, exec_plot, exec_log_box, robot_status_box],
            show_progress="hidden",
        )
        hazard_btn.click(
            drop_hazard, inputs=[hazard_row, hazard_col, path_state, robot_pos_state, hazards_state,
                                  risk_state, exec_log_state],
            outputs=[path_state, robot_pos_state, hazards_state, grid_state, exec_log_state, exec_plot, exec_log_box,
                     robot_status_box],
            show_progress="hidden",
        )

    return demo


if __name__ == "__main__":
    build_demo().launch(server_port=7860, css=CUSTOM_CSS, head=FONT_LINKS)
