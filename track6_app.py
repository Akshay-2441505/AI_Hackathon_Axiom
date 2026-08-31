import gradio as gr

import track6_logic as t6
from theme import CUSTOM_CSS, FONT_LINKS


def topbar_html(status="idle", status_text="IDLE"):
    return f"""
    <div class="ax-topbar">
      <div class="ax-brand">
        <span class="ax-wordmark">AXIOM</span>
        <span class="ax-agentname">Diagnosis Agent &middot; Knowledge-Based Agent (Propositional Logic)</span>
      </div>
      <span class="ax-pill {status}">{status_text}</span>
    </div>
    """


def classify_line(line):
    if "-> TRUE" in line or "is TRUE" in line:
        return "ok"
    if "-> FALSE" in line or "is FALSE" in line:
        return "fail"
    if line.strip().startswith("Rule fired") or line.strip().startswith("Trying rule"):
        return "rule v"
    return "info"


def trace_to_console(title, trace_lines, empty_msg, thinking=False):
    if not trace_lines:
        return f"""
        <div class="ax-console">
          <div class="ax-console-title">{title}</div>
          <span class="ax-line info">{empty_msg}</span>
        </div>
        """
    lines_html = ""
    for line in trace_lines:
        cls = classify_line(line)
        safe = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        lines_html += f'<span class="ax-line {cls}">{safe}</span>'
    cursor = '<span class="ax-cursor"></span>' if thinking else ""
    return f"""
    <div class="ax-console">
      <div class="ax-console-title">{title}</div>
      {lines_html}{cursor}
    </div>
    """


def kpi_html_forward(n_symptoms, n_derived, n_rules_fired, top_diagnosis):
    return f"""
    <div class="ax-kpi-strip">
      <div class="ax-kpi"><div class="ax-kpi-label">Symptoms Selected</div><div class="ax-kpi-value">{n_symptoms}</div></div>
      <div class="ax-kpi"><div class="ax-kpi-label">Conditions Derived</div><div class="ax-kpi-value violet">{n_derived}</div></div>
      <div class="ax-kpi"><div class="ax-kpi-label">Rules Fired</div><div class="ax-kpi-value amber">{n_rules_fired}</div></div>
      <div class="ax-kpi"><div class="ax-kpi-label">Top Diagnosis</div><div class="ax-kpi-value" style="font-size:16px">{top_diagnosis or "—"}</div></div>
    </div>
    """


def kpi_html_backward(goal, result):
    if result is None:
        val_cls, val_text = "", "—"
    elif result:
        val_cls, val_text = "ok", "TRUE"
    else:
        val_cls, val_text = "fail", "FALSE"
    return f"""
    <div class="ax-kpi-strip">
      <div class="ax-kpi"><div class="ax-kpi-label">Queried Condition</div><div class="ax-kpi-value violet" style="font-size:18px">{(goal + "(x)") if goal else "—"}</div></div>
      <div class="ax-kpi"><div class="ax-kpi-label">Result</div><div class="ax-kpi-value {val_cls}">{val_text}</div></div>
    </div>
    """


def run_forward(selected_symptoms):
    selected_symptoms = selected_symptoms or []
    derived, trace, ranked, specificity = t6.forward_chaining(selected_symptoms)
    n_rules_fired = sum(1 for l in trace if l.strip().startswith("Rule fired"))
    top_diagnosis = f"{ranked[0]}(x)" if ranked else None
    console = trace_to_console("Reasoning Console &middot; Forward Chaining", trace, "", thinking=False)
    kpis = kpi_html_forward(len(selected_symptoms), len(derived), n_rules_fired, top_diagnosis)
    status = "ok" if derived else "idle"
    status_text = "DERIVED" if derived else "IDLE"
    return console, kpis, topbar_html(status, status_text)


def run_backward(goal, selected_symptoms):
    selected_symptoms = selected_symptoms or []
    if not goal:
        console = trace_to_console("Reasoning Console &middot; Backward Chaining", [], "Select a condition to query.")
        return console, kpi_html_backward(None, None), topbar_html()
    result, trace = t6.backward_chaining(goal, set(selected_symptoms))
    console = trace_to_console("Reasoning Console &middot; Backward Chaining", trace, "", thinking=False)
    kpis = kpi_html_backward(goal, result)
    status = "ok" if result else "fail"
    status_text = "PROVEN TRUE" if result else "PROVEN FALSE"
    return console, kpis, topbar_html(status, status_text)


def build_demo():
    with gr.Blocks(title="AXIOM · Diagnosis Agent") as demo:
        top_html = gr.HTML(topbar_html())

        gr.HTML(
            '<div class="ax-stepper violet">'
            '<div class="step"><span class="n">01</span><div class="txt">'
            '<span class="label">Check symptoms</span><span class="sub">KNOWN FACTS</span></div></div>'
            '<div class="step"><span class="n">02</span><div class="txt">'
            '<span class="label">Run forward chaining</span><span class="sub">DERIVE DIAGNOSIS</span></div></div>'
            '<div class="step"><span class="n">03</span><div class="txt">'
            '<span class="label">Query backward</span><span class="sub">PROVE OR DISPROVE</span></div></div>'
            '</div>'
        )

        gr.HTML(
            '<div class="ax-panel"><div class="ax-section-title">Patient Symptoms</div>'
            '<div class="ax-section-sub">Predicates over one patient <code>x</code>. Select what\'s present.</div></div>'
        )
        symptoms = gr.CheckboxGroup(
            choices=[(f"{s}(x)", s) for s in t6.SYMPTOMS], label=None, show_label=False
        )

        with gr.Row():
            with gr.Column():
                gr.HTML('<div class="ax-section-title" style="margin-top:6px">Forward Chaining</div>'
                        '<div class="ax-section-sub">Derive every condition supported by the known facts.</div>')
                fwd_btn = gr.Button("Run Forward Chaining", elem_classes=["ax-btn-violet"])
                fwd_console = gr.HTML(trace_to_console("Reasoning Console &middot; Forward Chaining", [], "Awaiting symptoms..."))
                fwd_kpis = gr.HTML(kpi_html_forward(0, 0, 0, None))

            with gr.Column():
                gr.HTML('<div class="ax-section-title" style="margin-top:6px">Backward Chaining Query</div>'
                        '<div class="ax-section-sub">Pick a condition and let the agent prove or disprove it.</div>')
                goal_dropdown = gr.Dropdown(
                    choices=[(f"{c}(x)", c) for c in t6.CONDITIONS], label="Condition to verify"
                )
                bwd_btn = gr.Button("Run Backward Chaining Query", elem_classes=["ax-btn-amber"])
                bwd_console = gr.HTML(trace_to_console("Reasoning Console &middot; Backward Chaining", [], "Awaiting query..."))
                bwd_kpis = gr.HTML(kpi_html_backward(None, None))

        fwd_btn.click(run_forward, inputs=[symptoms], outputs=[fwd_console, fwd_kpis, top_html], show_progress="minimal")
        bwd_btn.click(run_backward, inputs=[goal_dropdown, symptoms], outputs=[bwd_console, bwd_kpis, top_html],
                      show_progress="minimal")

    return demo


if __name__ == "__main__":
    build_demo().launch(server_port=7861, css=CUSTOM_CSS, head=FONT_LINKS)
