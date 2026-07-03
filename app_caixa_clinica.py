# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os
from datetime import datetime

# Tenta importar PIL para logo; se não tiver instalado, continua sem imagem
try:
    from PIL import Image, ImageTk
    PIL_DISPONIVEL = True
except ImportError:
    PIL_DISPONIVEL = False

# ══════════════════════════════════════════════
#  PALETA DE CORES — DASHBOARD VERDE SAÚDE
# ══════════════════════════════════════════════
COR = {
    "bg_base":       "#F0F4F3",   # fundo geral cinza-esverdeado suave
    "bg_card":       "#FFFFFF",   # cards brancos
    "bg_sidebar":    "#1A2E2A",   # sidebar verde escuro
    "primaria":      "#2A9D6F",   # verde principal
    "primaria_dark": "#1F7A55",   # hover/pressed
    "acento":        "#3ABFA8",   # ciano-verde para destaques
    "perigo":        "#E05252",   # vermelho suave
    "aviso":         "#E8A838",   # amarelo/laranja
    "sucesso":       "#2A9D6F",
    "texto":         "#1C2B27",
    "texto_sub":     "#5A7A72",
    "borda":         "#D4E6DF",
    "hover_row":     "#EAF5F0",
    "tab_ativa":     "#2A9D6F",
    "tab_inativa":   "#2C4A42",
    "white":         "#FFFFFF",
}

FONT_TITULO  = ("Segoe UI", 13, "bold")
FONT_LABEL   = ("Segoe UI", 10, "bold")
FONT_NORMAL  = ("Segoe UI", 10)
FONT_SMALL   = ("Segoe UI", 9)
FONT_MONO    = ("Consolas", 10)
FONT_GRANDE  = ("Segoe UI", 16, "bold")
FONT_VALOR   = ("Segoe UI", 14, "bold")


def card(parent, titulo=None, **kwargs):
    """Cria um frame estilo card com borda sutil e fundo branco."""
    outer = tk.Frame(parent, bg=COR["borda"], bd=0)
    inner = tk.Frame(outer, bg=COR["bg_card"], padx=16, pady=12)
    inner.pack(fill="both", expand=True, padx=1, pady=1)
    if titulo:
        tk.Label(inner, text=titulo, font=FONT_LABEL,
                 bg=COR["bg_card"], fg=COR["primaria"]).pack(anchor="w", pady=(0, 8))
    return outer, inner


def btn_primary(parent, text, command, cor=None, **kwargs):
    cor = cor or COR["primaria"]
    b = tk.Button(parent, text=text, command=command,
                  bg=cor, fg=COR["white"],
                  font=("Segoe UI", 10, "bold"),
                  relief="flat", bd=0, cursor="hand2",
                  activebackground=COR["primaria_dark"],
                  activeforeground=COR["white"],
                  padx=16, pady=8, **kwargs)
    b.bind("<Enter>", lambda e: b.config(bg=COR["primaria_dark"]))
    b.bind("<Leave>", lambda e: b.config(bg=cor))
    return b


def entry_moderno(parent, width=18, **kwargs):
    e = tk.Entry(parent, font=FONT_NORMAL, width=width,
                 bg=COR["bg_base"], fg=COR["texto"],
                 relief="flat", bd=0,
                 insertbackground=COR["primaria"],
                 highlightthickness=1,
                 highlightcolor=COR["primaria"],
                 highlightbackground=COR["borda"], **kwargs)
    return e


def label_metric(parent, titulo, valor_inicial="R$ 0,00", cor_valor=None):
    """Mini card de métrica estilo dashboard."""
    cor_valor = cor_valor or COR["primaria"]
    frame = tk.Frame(parent, bg=COR["bg_card"],
                     highlightthickness=1, highlightbackground=COR["borda"])
    tk.Label(frame, text=titulo, font=FONT_SMALL,
             bg=COR["bg_card"], fg=COR["texto_sub"]).pack(anchor="w", padx=12, pady=(10, 0))
    lbl = tk.Label(frame, text=valor_inicial, font=FONT_VALOR,
                   bg=COR["bg_card"], fg=cor_valor)
    lbl.pack(anchor="w", padx=12, pady=(0, 10))
    return frame, lbl


class CaixaClinica:
    # ── Nome e logo da clínica ── edite aqui ──────────────────
    NOME_CLINICA = "Clínica Nossa Senhora da Conceição"   # <- troque pelo nome real
    LOGO_PATH    = "logo.png"              # <- coloque logo.png na mesma pasta do .py
    # ──────────────────────────────────────────────────────────

    def __init__(self, root):
        self.root = root
        self.root.title("CaixaSaúde — Sistema de Caixa Clínico")
        self.root.geometry("1280x820")
        self.root.configure(bg=COR["bg_base"])
        self.root.resizable(True, True)

        self._logo_img = None  # referência para não ser coletada pelo GC

        self.conectar_banco()
        self.valores_disponiveis = [100.0, 50.0, 20.0, 10.0, 5.0, 2.0, 1.0, 0.50, 0.25, 0.10, 0.05]
        self.estrategias_atuais = []

        self._aplicar_estilos_ttk()
        self._criar_topbar()
        self._criar_layout_principal()
        # Verifica reset de gaveta APOS criar os widgets
        self._verificar_reset_gaveta_por_data()

    # ── ESTILOS TTK ──────────────────────────────────────────
    def _aplicar_estilos_ttk(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TNotebook", background=COR["bg_sidebar"], borderwidth=0, tabmargins=0)
        style.configure("TNotebook.Tab",
                        background=COR["tab_inativa"], foreground=COR["white"],
                        font=("Segoe UI", 10, "bold"),
                        padding=[18, 10], borderwidth=0)
        style.map("TNotebook.Tab",
                  background=[("selected", COR["tab_ativa"])],
                  foreground=[("selected", COR["white"])])

        style.configure("Treeview",
                        background=COR["bg_card"],
                        fieldbackground=COR["bg_card"],
                        foreground=COR["texto"],
                        font=FONT_NORMAL,
                        rowheight=32,
                        borderwidth=0)
        style.configure("Treeview.Heading",
                        background=COR["primaria"],
                        foreground=COR["white"],
                        font=("Segoe UI", 10, "bold"),
                        relief="flat", borderwidth=0)
        style.map("Treeview",
                  background=[("selected", COR["acento"])],
                  foreground=[("selected", COR["white"])])

        style.configure("Vertical.TScrollbar",
                        background=COR["borda"],
                        troughcolor=COR["bg_base"],
                        borderwidth=0, arrowsize=14)

        style.configure("TCombobox",
                        fieldbackground=COR["bg_base"],
                        background=COR["bg_base"],
                        foreground=COR["texto"],
                        font=FONT_NORMAL,
                        padding=6)

        style.configure("TRadiobutton",
                        background=COR["bg_card"],
                        foreground=COR["texto"],
                        font=FONT_NORMAL)

    # ── TOP BAR ──────────────────────────────────────────────
    def _criar_topbar(self):
        bar = tk.Frame(self.root, bg=COR["bg_sidebar"], height=68)
        bar.pack(fill="x", side="top")
        bar.pack_propagate(False)

        # ── Bloco esquerdo: logo + nome da clínica ────────────
        bloco_esq = tk.Frame(bar, bg=COR["bg_sidebar"])
        bloco_esq.pack(side="left", padx=18, pady=8)

        # Tenta carregar logo do arquivo
        logo_carregada = False
        if PIL_DISPONIVEL:
            # Procura na mesma pasta do script
            script_dir = os.path.dirname(os.path.abspath(__file__))
            logo_path = os.path.join(script_dir, self.LOGO_PATH)
            if os.path.exists(logo_path):
                try:
                    img = Image.open(logo_path)
                    # Redimensiona mantendo proporção para caber em 44px de altura
                    h_alvo = 44
                    ratio = h_alvo / img.height
                    img = img.resize((int(img.width * ratio), h_alvo), Image.LANCZOS)
                    self._logo_img = ImageTk.PhotoImage(img)
                    tk.Label(bloco_esq, image=self._logo_img,
                             bg=COR["bg_sidebar"]).pack(side="left", padx=(0, 10))
                    logo_carregada = True
                except Exception:
                    pass

        # Se não carregou logo, usa símbolo ✚ como fallback
        if not logo_carregada:
            tk.Label(bloco_esq, text="✚", font=("Segoe UI", 26, "bold"),
                     bg=COR["bg_sidebar"], fg=COR["acento"]).pack(side="left", padx=(0, 8))

        # Nome da clínica em duas linhas
        bloco_nome = tk.Frame(bloco_esq, bg=COR["bg_sidebar"])
        bloco_nome.pack(side="left")
        tk.Label(bloco_nome, text=self.NOME_CLINICA,
                 font=("Segoe UI", 14, "bold"),
                 bg=COR["bg_sidebar"], fg=COR["white"]).pack(anchor="w")
        tk.Label(bloco_nome, text="Sistema de Caixa Interno",
                 font=("Segoe UI", 8),
                 bg=COR["bg_sidebar"], fg=COR["acento"]).pack(anchor="w")

        # ── Bloco direito: data/hora ──────────────────────────
        bloco_dir = tk.Frame(bar, bg=COR["bg_sidebar"])
        bloco_dir.pack(side="right", padx=24)
        self.lbl_data_hora = tk.Label(bloco_dir, text="",
                                       font=("Segoe UI", 10),
                                       bg=COR["bg_sidebar"], fg=COR["acento"])
        self.lbl_data_hora.pack()
        self._atualizar_relogio()

    def _atualizar_relogio(self):
        agora = datetime.now().strftime("%d/%m/%Y  %H:%M:%S")
        self.lbl_data_hora.config(text=agora)
        self.root.after(1000, self._atualizar_relogio)

    # ── LAYOUT PRINCIPAL COM ABAS ─────────────────────────────
    def _criar_layout_principal(self):
        self.abas = ttk.Notebook(self.root)
        self.abas.pack(fill="both", expand=True, padx=0, pady=0)

        self.aba_venda    = tk.Frame(self.abas, bg=COR["bg_base"])
        self.aba_gaveta   = tk.Frame(self.abas, bg=COR["bg_base"])
        self.aba_historico= tk.Frame(self.abas, bg=COR["bg_base"])
        self.aba_busca    = tk.Frame(self.abas, bg=COR["bg_base"])

        self.abas.add(self.aba_venda,     text="  💵  Nova Venda  ")
        self.abas.add(self.aba_gaveta,    text="  📥  Gaveta  ")
        self.abas.add(self.aba_historico, text="  📊  Vendas de Hoje  ")
        self.abas.add(self.aba_busca,     text="  🔍  Histórico  ")

        self.configurar_aba_venda()
        self.configurar_aba_gaveta()
        self.configurar_aba_historico()
        self.configurar_aba_busca()

    # ══════════════════════════════════════════════
    #  ABA 1 — NOVA VENDA
    # ══════════════════════════════════════════════
    def configurar_aba_venda(self):
        pad = tk.Frame(self.aba_venda, bg=COR["bg_base"])
        pad.pack(fill="both", expand=True, padx=20, pady=16)

        # ── Linha superior: métricas rápidas ─────────────────
        row_metrics = tk.Frame(pad, bg=COR["bg_base"])
        row_metrics.pack(fill="x", pady=(0, 14))

        _, self.lbl_troco_metric = label_metric(row_metrics, "Troco Calculado", "R$ 0,00", COR["primaria"])
        self.lbl_troco_metric.master.pack(side="left", padx=(0, 10), ipadx=10)

        _, self.lbl_faturamento_metric = label_metric(row_metrics, "Faturamento Hoje", "R$ 0,00", COR["acento"])
        self.lbl_faturamento_metric.master.pack(side="left", padx=(0, 10), ipadx=10)

        _, self.lbl_status_gaveta = label_metric(row_metrics, "Total na Gaveta", "R$ 0,00", COR["texto_sub"])
        self.lbl_status_gaveta.master.pack(side="left", ipadx=10)

        # ── Corpo: 2 colunas ──────────────────────────────────
        corpo = tk.Frame(pad, bg=COR["bg_base"])
        corpo.pack(fill="both", expand=True)
        corpo.columnconfigure(0, weight=2)
        corpo.columnconfigure(1, weight=1)
        corpo.rowconfigure(0, weight=1)

        col_esq = tk.Frame(corpo, bg=COR["bg_base"])
        col_esq.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        col_dir = tk.Frame(corpo, bg=COR["bg_base"])
        col_dir.grid(row=0, column=1, sticky="nsew")

        # ── CARD: Identificação ───────────────────────────────
        c_outer, c_inner = card(col_esq, "👤  Identificação do Paciente")
        c_outer.pack(fill="x", pady=(0, 10))

        row0 = tk.Frame(c_inner, bg=COR["bg_card"])
        row0.pack(fill="x", pady=4)

        tk.Label(row0, text="Tipo:", font=FONT_LABEL, bg=COR["bg_card"], fg=COR["texto_sub"]).pack(side="left")
        self.var_tipo_paciente = tk.StringVar(value="Matriculado")
        for val in ["Matriculado", "Particular"]:
            ttk.Radiobutton(row0, text=val, variable=self.var_tipo_paciente,
                            value=val, command=self.alternar_tipo_paciente,
                            style="TRadiobutton").pack(side="left", padx=10)

        row1 = tk.Frame(c_inner, bg=COR["bg_card"])
        row1.pack(fill="x", pady=6)

        tk.Label(row1, text="Matrícula", font=FONT_LABEL, bg=COR["bg_card"], fg=COR["texto_sub"]).grid(row=0, column=0, sticky="w")
        self.ent_matricula = entry_moderno(row1, width=14)
        self.ent_matricula.grid(row=1, column=0, padx=(0, 16), pady=2)

        tk.Label(row1, text="Nome do Paciente", font=FONT_LABEL, bg=COR["bg_card"], fg=COR["texto_sub"]).grid(row=0, column=1, sticky="w")
        self.ent_nome_paciente = entry_moderno(row1, width=38)
        self.ent_nome_paciente.grid(row=1, column=1, pady=2)

        # ── CARD: Transação ───────────────────────────────────
        c2_outer, c2_inner = card(col_esq, "💳  Dados da Transação")
        c2_outer.pack(fill="x", pady=(0, 10))

        row2 = tk.Frame(c2_inner, bg=COR["bg_card"])
        row2.pack(fill="x", pady=4)

        tk.Label(row2, text="Tipo de Entrada", font=FONT_LABEL, bg=COR["bg_card"], fg=COR["texto_sub"]).grid(row=0, column=0, sticky="w")
        self.cb_tipo_entrada = ttk.Combobox(row2, values=["Consulta", "Exame", "Procedimento", "Mensalidade", "Outros"],
                                             font=FONT_NORMAL, state="readonly", width=16)
        self.cb_tipo_entrada.current(0)
        self.cb_tipo_entrada.grid(row=1, column=0, padx=(0, 16), pady=2)

        tk.Label(row2, text="Descrição / Profissional", font=FONT_LABEL, bg=COR["bg_card"], fg=COR["texto_sub"]).grid(row=0, column=1, sticky="w")
        self.ent_detalhes = entry_moderno(row2, width=36)
        self.ent_detalhes.grid(row=1, column=1, pady=2)

        row3 = tk.Frame(c2_inner, bg=COR["bg_card"])
        row3.pack(fill="x", pady=(10, 4))

        # Valor Cobrado
        f_cob = tk.Frame(row3, bg=COR["bg_card"])
        f_cob.pack(side="left", padx=(0, 20))
        tk.Label(f_cob, text="Valor Cobrado (R$)", font=FONT_LABEL, bg=COR["bg_card"], fg=COR["texto_sub"]).pack(anchor="w")
        self.ent_cobrado = entry_moderno(f_cob, width=16)
        self.ent_cobrado.pack(pady=2)
        self.ent_cobrado.config(font=("Segoe UI", 13, "bold"), fg=COR["texto"])

        # Valor Pago
        f_pago = tk.Frame(row3, bg=COR["bg_card"])
        f_pago.pack(side="left")
        tk.Label(f_pago, text="Valor Pago (R$)", font=FONT_LABEL, bg=COR["bg_card"], fg=COR["texto_sub"]).pack(anchor="w")
        self.ent_pago = entry_moderno(f_pago, width=16)
        self.ent_pago.pack(pady=2)
        self.ent_pago.config(font=("Segoe UI", 13, "bold"), fg=COR["texto"])

        self.ent_cobrado.bind("<KeyRelease>", lambda e: self.atualizar_analise_troco_tempo_real())
        self.ent_pago.bind("<KeyRelease>",    lambda e: self.atualizar_analise_troco_tempo_real())

        # ── Observações ───────────────────────────────────────
        c3_outer, c3_inner = card(col_esq, "📝  Observações do Caixa")
        c3_outer.pack(fill="x", pady=(0, 10))
        self.ent_observacao = entry_moderno(c3_inner, width=70)
        self.ent_observacao.pack(fill="x")

        # ── Botão Confirmar ───────────────────────────────────
        self.btn_confirmar_venda = btn_primary(
            col_esq, "  💾  Confirmar e Registrar Venda  ",
            self.tentar_finalizar_venda, cor=COR["primaria"])
        self.btn_confirmar_venda.config(font=("Segoe UI", 12, "bold"), pady=12)
        self.btn_confirmar_venda.pack(fill="x", pady=6)

        # ── COLUNA DIREITA: Painel de Soluções ────────────────
        c_dir_outer, c_dir_inner = card(col_dir, "💡  Painel de Soluções Inteligentes")
        c_dir_outer.pack(fill="both", expand=True)

        tk.Label(c_dir_inner, text="Soluções alternativas disponíveis:",
                 font=FONT_SMALL, bg=COR["bg_card"], fg=COR["texto_sub"]).pack(anchor="w", pady=(0, 6))

        # Treeview de estratégias
        frame_tree = tk.Frame(c_dir_inner, bg=COR["borda"], bd=0)
        frame_tree.pack(fill="both", expand=True)

        self.tree_estrategias = ttk.Treeview(frame_tree, columns=("#", "desc"), show="headings", height=8)
        self.tree_estrategias.heading("#", text="#")
        self.tree_estrategias.heading("desc", text="Soluções Disponíveis")
        self.tree_estrategias.column("#", width=30, anchor="center")
        self.tree_estrategias.column("desc", width=340, anchor="w")

        sb = ttk.Scrollbar(frame_tree, orient="vertical", command=self.tree_estrategias.yview)
        self.tree_estrategias.configure(yscrollcommand=sb.set)
        self.tree_estrategias.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self.btn_aplicar_solucao = btn_primary(
            c_dir_inner, "⚡  Aplicar Solução Selecionada",
            self.aplicar_estrategia_selecionada, cor=COR["acento"])
        self.btn_aplicar_solucao.config(state="disabled")
        self.btn_aplicar_solucao.pack(fill="x", pady=(8, 6))

        tk.Label(c_dir_inner, text="📌  Instruções de Entrega:",
                 font=FONT_LABEL, bg=COR["bg_card"], fg=COR["texto_sub"]).pack(anchor="w")

        self.txt_instrucoes_troco = tk.Text(c_dir_inner, height=9,
                                             font=FONT_MONO,
                                             bg=COR["bg_base"], fg=COR["texto"],
                                             relief="flat", bd=0,
                                             highlightthickness=1,
                                             highlightbackground=COR["borda"],
                                             padx=10, pady=8)
        self.txt_instrucoes_troco.pack(fill="both", expand=True, pady=(4, 0))

    # ══════════════════════════════════════════════
    #  ABA 2 — GAVETA
    # ══════════════════════════════════════════════
    def configurar_aba_gaveta(self):
        pad = tk.Frame(self.aba_gaveta, bg=COR["bg_base"])
        pad.pack(fill="both", expand=True, padx=30, pady=20)

        tk.Label(pad, text="Estoque de Cédulas e Moedas na Gaveta",
                 font=FONT_GRANDE, bg=COR["bg_base"], fg=COR["texto"]).pack(anchor="w", pady=(0, 4))
        tk.Label(pad, text="Atualize as quantidades físicas abaixo. O sistema descontará automaticamente ao registrar trocos.",
                 font=FONT_SMALL, bg=COR["bg_base"], fg=COR["texto_sub"]).pack(anchor="w", pady=(0, 16))

        c_outer, c_inner = card(pad)
        c_outer.pack(fill="x", pady=(0, 16))

        self.inputs_gaveta = {}
        grid = tk.Frame(c_inner, bg=COR["bg_card"])
        grid.pack()

        for idx, valor in enumerate(self.valores_disponiveis):
            lin = idx // 4
            col_base = (idx % 4) * 3

            tipo = "💵" if valor >= 2.0 else "🪙"
            tk.Label(grid, text=f"{tipo} R$ {valor:6.2f}",
                     font=("Segoe UI", 11, "bold"),
                     bg=COR["bg_card"], fg=COR["texto"]).grid(row=lin, column=col_base, padx=10, pady=10, sticky="e")

            tk.Label(grid, text="un.", font=FONT_SMALL,
                     bg=COR["bg_card"], fg=COR["texto_sub"]).grid(row=lin, column=col_base+2, sticky="w")

            ent = entry_moderno(grid, width=7, justify="center")
            ent.insert(0, "0")  # sempre inicia zerado; o reset/restauro cuida do valor real
            ent.grid(row=lin, column=col_base+1, padx=6, pady=10)
            ent.bind("<KeyRelease>", lambda e: self.recalcular_total_gaveta())
            ent.bind("<FocusOut>",   lambda e: self.recalcular_total_gaveta())
            self.inputs_gaveta[valor] = ent

        # Metric total (sem chamar recalcular aqui — o _verificar_reset faz isso depois)
        _, self.lbl_total_gaveta = label_metric(pad, "Total Disponível na Gaveta", "R$ 0,00", COR["primaria"])
        self.lbl_total_gaveta.master.pack(anchor="w")

    # ══════════════════════════════════════════════
    #  ABA 3 — HISTÓRICO DE HOJE
    # ══════════════════════════════════════════════
    def configurar_aba_historico(self):
        pad = tk.Frame(self.aba_historico, bg=COR["bg_base"])
        pad.pack(fill="both", expand=True, padx=20, pady=16)

        tk.Label(pad, text="Vendas Registradas Hoje",
                 font=FONT_GRANDE, bg=COR["bg_base"], fg=COR["texto"]).pack(anchor="w", pady=(0, 12))

        frame_tree = tk.Frame(pad, bg=COR["borda"])
        frame_tree.pack(fill="both", expand=True)

        colunas = ("Matricula", "Paciente", "Tipo", "Descricao", "Cobrado", "Troco", "Obs")
        self.tree_hoje = ttk.Treeview(frame_tree, columns=colunas, show="headings")

        for col, w, anc in [
            ("Matricula", 90, "center"), ("Paciente", 190, "w"),
            ("Tipo", 110, "center"), ("Descricao", 210, "w"),
            ("Cobrado", 100, "center"), ("Troco", 100, "center"), ("Obs", 230, "w")
        ]:
            self.tree_hoje.heading(col, text=col)
            self.tree_hoje.column(col, width=w, anchor=anc)

        sb2 = ttk.Scrollbar(frame_tree, orient="vertical", command=self.tree_hoje.yview)
        self.tree_hoje.configure(yscrollcommand=sb2.set)
        self.tree_hoje.pack(side="left", fill="both", expand=True)
        sb2.pack(side="right", fill="y")

        self.tree_hoje.tag_configure("par",   background=COR["bg_card"])
        self.tree_hoje.tag_configure("impar", background=COR["hover_row"])

        rodape = tk.Frame(pad, bg=COR["bg_base"])
        rodape.pack(fill="x", pady=10)
        _, self.lbl_faturamento_hoje = label_metric(rodape, "Faturamento Líquido de Hoje", "R$ 0,00", COR["primaria"])
        self.lbl_faturamento_hoje.master.pack(side="left")

        self.atualizar_historico_hoje()

    def atualizar_historico_hoje(self):
        for item in self.tree_hoje.get_children():
            self.tree_hoje.delete(item)

        data_atual = datetime.now().strftime("%d/%m/%Y")
        try:
            self.cursor.execute(
                "SELECT matricula, paciente, tipo_entrada, detalhes, cobrado, troco, observacao FROM vendas WHERE data=?",
                (data_atual,))
            linhas = self.cursor.fetchall()
        except sqlite3.OperationalError:
            linhas = []

        total = 0
        for i, linha in enumerate(linhas):
            tag = "par" if i % 2 == 0 else "impar"
            self.tree_hoje.insert("", tk.END, values=(
                linha[0] or "-", linha[1] or "-", linha[2] or "Outros",
                linha[3], f"R$ {linha[4]:.2f}", f"R$ {linha[5]:.2f}",
                linha[6] or "Regular"), tags=(tag,))
            total += linha[4]

        self.lbl_faturamento_hoje.config(text=f"R$ {total:.2f}")
        # atualiza métrica na aba 1
        self.lbl_faturamento_metric.config(text=f"R$ {total:.2f}")

    # ══════════════════════════════════════════════
    #  ABA 4 — BUSCA HISTÓRICO
    # ══════════════════════════════════════════════
    def configurar_aba_busca(self):
        pad = tk.Frame(self.aba_busca, bg=COR["bg_base"])
        pad.pack(fill="both", expand=True, padx=20, pady=16)

        tk.Label(pad, text="Consultar Histórico por Data",
                 font=FONT_GRANDE, bg=COR["bg_base"], fg=COR["texto"]).pack(anchor="w", pady=(0, 12))

        barra = tk.Frame(pad, bg=COR["bg_base"])
        barra.pack(fill="x", pady=(0, 12))

        tk.Label(barra, text="Data (DD/MM/AAAA):", font=FONT_LABEL,
                 bg=COR["bg_base"], fg=COR["texto_sub"]).pack(side="left", padx=(0, 8))
        self.ent_data_busca = entry_moderno(barra, width=14)
        self.ent_data_busca.insert(0, datetime.now().strftime("%d/%m/%Y"))
        self.ent_data_busca.pack(side="left", padx=(0, 10))

        btn_primary(barra, "🔍  Buscar Registros",
                    self.buscar_data_especifica, cor=COR["aviso"]).pack(side="left")

        frame_tree2 = tk.Frame(pad, bg=COR["borda"])
        frame_tree2.pack(fill="both", expand=True)

        colunas2 = ("Data", "Matricula", "Paciente", "Tipo", "Descricao", "Cobrado", "Troco")
        self.tree_busca = ttk.Treeview(frame_tree2, columns=colunas2, show="headings")

        for col, w, anc in [
            ("Data", 100, "center"), ("Matricula", 90, "center"),
            ("Paciente", 190, "w"), ("Tipo", 110, "center"),
            ("Descricao", 220, "w"), ("Cobrado", 100, "center"), ("Troco", 100, "center")
        ]:
            self.tree_busca.heading(col, text=col)
            self.tree_busca.column(col, width=w, anchor=anc)

        sb3 = ttk.Scrollbar(frame_tree2, orient="vertical", command=self.tree_busca.yview)
        self.tree_busca.configure(yscrollcommand=sb3.set)
        self.tree_busca.pack(side="left", fill="both", expand=True)
        sb3.pack(side="right", fill="y")

        rodape2 = tk.Frame(pad, bg=COR["bg_base"])
        rodape2.pack(fill="x", pady=10)
        _, self.lbl_faturamento_busca = label_metric(rodape2, "Faturamento no Dia Selecionado", "R$ 0,00", COR["aviso"])
        self.lbl_faturamento_busca.master.pack(side="left")

    def buscar_data_especifica(self):
        data = self.ent_data_busca.get().strip()
        for item in self.tree_busca.get_children():
            self.tree_busca.delete(item)
        try:
            self.cursor.execute(
                "SELECT data, matricula, paciente, tipo_entrada, detalhes, cobrado, troco FROM vendas WHERE data=?",
                (data,))
            linhas = self.cursor.fetchall()
        except sqlite3.OperationalError:
            linhas = []

        if not linhas:
            messagebox.showinfo("Sem resultados", f"Nenhum registro encontrado para {data}.")
            self.lbl_faturamento_busca.config(text="R$ 0,00")
            return

        total = 0
        for i, linha in enumerate(linhas):
            tag = "par" if i % 2 == 0 else "impar"
            self.tree_busca.insert("", tk.END,
                values=(linha[0], linha[1] or "-", linha[2] or "-",
                        linha[3] or "Outros", linha[4],
                        f"R$ {linha[5]:.2f}", f"R$ {linha[6]:.2f}"), tags=(tag,))
            total += linha[5]
        self.lbl_faturamento_busca.config(text=f"R$ {total:.2f}")

    # ══════════════════════════════════════════════
    #  BANCO DE DADOS
    # ══════════════════════════════════════════════
    def conectar_banco(self):
        self.conn = sqlite3.connect("historico_caixa.db")
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS vendas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data TEXT, tipo_paciente TEXT, matricula TEXT,
                paciente TEXT, tipo_entrada TEXT, detalhes TEXT,
                cobrado REAL, pago REAL, troco REAL, observacao TEXT
            )
        """)
        # Tabela para persistência da gaveta por dia
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS gaveta_estado (
                data TEXT PRIMARY KEY,
                r100 INTEGER DEFAULT 0, r50 INTEGER DEFAULT 0,
                r20  INTEGER DEFAULT 0, r10 INTEGER DEFAULT 0,
                r5   INTEGER DEFAULT 0, r2  INTEGER DEFAULT 0,
                r1   INTEGER DEFAULT 0, c50 INTEGER DEFAULT 0,
                c25  INTEGER DEFAULT 0, c10 INTEGER DEFAULT 0,
                c05  INTEGER DEFAULT 0
            )
        """)
        self.conn.commit()
        for col, tipo in [("tipo_paciente","TEXT"),("matricula","TEXT"),
                           ("paciente","TEXT"),("tipo_entrada","TEXT"),("observacao","TEXT")]:
            try:
                self.cursor.execute(f"ALTER TABLE vendas ADD COLUMN {col} {tipo}")
            except sqlite3.OperationalError:
                pass
        self.conn.commit()

    # ══════════════════════════════════════════════
    #  LÓGICA (idêntica à v5, apenas integrada)
    # ══════════════════════════════════════════════
    def alternar_tipo_paciente(self):
        if self.var_tipo_paciente.get() == "Particular":
            self.ent_matricula.delete(0, tk.END)
            self.ent_matricula.insert(0, "Particular")
            self.ent_matricula.config(state="disabled")
        else:
            self.ent_matricula.config(state="normal")
            self.ent_matricula.delete(0, tk.END)
        self.atualizar_analise_troco_tempo_real()

    def obter_saldo_gaveta_atual(self):
        caixa = {}
        for valor, ent in self.inputs_gaveta.items():
            c = ent.get().strip()
            try:
                caixa[valor] = int(c) if c else 0
            except ValueError:
                caixa[valor] = 0
        return caixa

    def recalcular_total_gaveta(self):
        """Recalcula o total E salva no banco — usado nas interações do usuário."""
        caixa = self.obter_saldo_gaveta_atual()
        total = sum(v * q for v, q in caixa.items())
        self.lbl_total_gaveta.config(text=f"R$ {total:.2f}")
        self.lbl_status_gaveta.config(text=f"R$ {total:.2f}")
        # Salva estado atual no banco para o dia de hoje
        self._salvar_estado_gaveta()

    def _recalcular_total_sem_salvar(self):
        """Apenas atualiza os labels — usado na inicialização para não sobrescrever o banco."""
        caixa = self.obter_saldo_gaveta_atual()
        total = sum(v * q for v, q in caixa.items())
        self.lbl_total_gaveta.config(text=f"R$ {total:.2f}")
        self.lbl_status_gaveta.config(text=f"R$ {total:.2f}")

    # ── PERSISTÊNCIA E RESET DIÁRIO DA GAVETA ────────────────
    # Mapeamento: valor float -> coluna na tabela gaveta_estado
    _COL_GAVETA = {
        100.0: "r100", 50.0: "r50", 20.0: "r20", 10.0: "r10",
          5.0: "r5",    2.0: "r2",   1.0: "r1",  0.50: "c50",
         0.25: "c25",  0.10: "c10", 0.05: "c05"
    }

    def _verificar_reset_gaveta_por_data(self):
        """
        Ao abrir o app:
        - Se já existe registro do dia de HOJE no banco → restaura os valores salvos.
        - Se não existe (dia novo) → zera tudo e cria registro zerado para hoje.
        """
        hoje = datetime.now().strftime("%d/%m/%Y")
        self.cursor.execute("SELECT * FROM gaveta_estado WHERE data=?", (hoje,))
        linha = self.cursor.fetchone()

        if linha:
            # Restaura o estado salvo do dia de hoje
            colunas = ["data"] + list(self._COL_GAVETA.values())
            for i, valor in enumerate(self.valores_disponiveis):
                col = self._COL_GAVETA[valor]
                idx = colunas.index(col)
                qtd = linha[idx] if linha[idx] is not None else 0
                ent = self.inputs_gaveta[valor]
                ent.delete(0, tk.END)
                ent.insert(0, str(qtd))
        else:
            # Dia novo: zera todos os campos
            for ent in self.inputs_gaveta.values():
                ent.delete(0, tk.END)
                ent.insert(0, "0")
            # Cria registro zerado para hoje
            cols = ", ".join(self._COL_GAVETA.values())
            placeholders = ", ".join(["0"] * len(self._COL_GAVETA))
            self.cursor.execute(
                f"INSERT OR IGNORE INTO gaveta_estado (data, {cols}) VALUES (?, {placeholders})",
                (hoje,))
            self.conn.commit()

        self._recalcular_total_sem_salvar()

    def _salvar_estado_gaveta(self):
        """Persiste o estado atual da gaveta no banco para o dia de hoje."""
        hoje = datetime.now().strftime("%d/%m/%Y")
        caixa = self.obter_saldo_gaveta_atual()
        sets = ", ".join(f"{self._COL_GAVETA[v]}=?" for v in self.valores_disponiveis)
        vals = [caixa[v] for v in self.valores_disponiveis] + [hoje]
        self.cursor.execute(
            f"INSERT INTO gaveta_estado (data, {', '.join(self._COL_GAVETA.values())}) "
            f"VALUES (?, {', '.join(['?']*len(self._COL_GAVETA))}) "
            f"ON CONFLICT(data) DO UPDATE SET {sets}",
            [hoje] + [caixa[v] for v in self.valores_disponiveis] + [caixa[v] for v in self.valores_disponiveis]
        )
        self.conn.commit()

    def simular_troco(self, valor_troco, caixa_simulado):
        troco_cents = round(valor_troco * 100)
        notas = {}
        for v in self.valores_disponiveis:
            vc = round(v * 100)
            usar = min(troco_cents // vc, caixa_simulado[v])
            if usar > 0:
                notas[v] = usar
                troco_cents -= usar * vc
        if troco_cents == 0:
            return True, formatar_dicionario_notas(notas), notas
        return False, None, None

    def atualizar_analise_troco_tempo_real(self):
        self.lbl_troco_metric.config(text="R$ 0,00", fg=COR["primaria"])
        self.txt_instrucoes_troco.delete("1.0", tk.END)
        for item in self.tree_estrategias.get_children():
            self.tree_estrategias.delete(item)
        self.estrategias_atuais = []
        self.btn_aplicar_solucao.config(state="disabled")

        sc = self.ent_cobrado.get().replace(",", ".").strip()
        sp = self.ent_pago.get().replace(",", ".").strip()
        if not sc or not sp:
            return
        try:
            cobrado = float(sc)
            pago    = float(sp)
        except ValueError:
            self.txt_instrucoes_troco.insert(tk.END, "⚠️ Digite valores numéricos válidos.")
            return

        caixa = self.obter_saldo_gaveta_atual()

        if pago < cobrado:
            falta = round(cobrado - pago, 2)
            self.lbl_troco_metric.config(text=f"Falta R$ {falta:.2f}", fg=COR["perigo"])
            self.txt_instrucoes_troco.insert(tk.END,
                f"❌ VALOR INSUFICIENTE\nFaltam R$ {falta:.2f} para completar o pagamento.\n\nSugestões ao lado →")
            cnt = 1
            for nota in [2.0, 5.0, 10.0, 20.0, 50.0, 100.0]:
                ps = pago + nota
                if ps >= cobrado:
                    ts = round(ps - cobrado, 2)
                    if ts == 0:
                        desc = f"Pedir mais R$ {nota:.2f} → Conta exata, sem troco."
                        self.tree_estrategias.insert("", tk.END, values=(cnt, desc))
                        self.estrategias_atuais.append({"tipo": "ajuste_pago", "valor_novo_pago": ps, "obs": f"Adicionou R$ {nota:.2f}. Conta exata."})
                        cnt += 1
                    else:
                        ok, _, _ = self.simular_troco(ts, caixa)
                        if ok:
                            desc = f"Pedir mais R$ {nota:.2f} → Devolver R$ {ts:.2f} em notas."
                            self.tree_estrategias.insert("", tk.END, values=(cnt, desc))
                            self.estrategias_atuais.append({"tipo": "ajuste_pago", "valor_novo_pago": ps, "obs": f"Adicionou R$ {nota:.2f}. Troco de R$ {ts:.2f}."})
                            cnt += 1
            if cnt > 1:
                self.btn_aplicar_solucao.config(state="normal")
            return

        troco = round(pago - cobrado, 2)
        self.lbl_troco_metric.config(
            text=f"R$ {troco:.2f}",
            fg=COR["sucesso"] if troco == 0 else COR["primaria"])

        if troco == 0:
            self.txt_instrucoes_troco.insert(tk.END, "✅ Valor exato! Nenhum troco necessário.")
            return

        ok, texto, _ = self.simular_troco(troco, caixa)
        if ok:
            self.txt_instrucoes_troco.insert(tk.END, "💵 TROCO DISPONÍVEL NA GAVETA:\n\n" + texto)
            self.tree_estrategias.insert("", tk.END, values=("✓", "Estoque normal atende. Pronto para salvar."))
            return

        self.txt_instrucoes_troco.insert(tk.END,
            f"⚠️ Gaveta sem combinação exata para R$ {troco:.2f}\nEscolha uma solução alternativa →")
        cnt = 1
        for ajuda in [0.05, 0.10, 0.25, 0.50, 1.00, 2.00, 5.00, 10.00, 20.00, 50.00]:
            nt = round(troco + ajuda, 2)
            ok2, _, _ = self.simular_troco(nt, caixa)
            if ok2:
                desc = f"Pedir R$ {ajuda:.2f} ao paciente → Devolver R$ {nt:.2f}."
                self.tree_estrategias.insert("", tk.END, values=(cnt, desc))
                self.estrategias_atuais.append({"tipo": "ajuste_pago_com_ajuda",
                                                 "valor_novo_pago": pago + ajuda,
                                                 "obs": f"Paciente ajudou com R$ {ajuda:.2f}."})
                cnt += 1

        self.tree_estrategias.insert("", tk.END, values=(cnt, f"Liberar manualmente — troco de R$ {troco:.2f} resolvido externamente."))
        self.estrategias_atuais.append({"tipo": "forcar_manual", "obs": "Troco resolvido manualmente."})
        if cnt >= 1:
            self.btn_aplicar_solucao.config(state="normal")

    def aplicar_estrategia_selecionada(self):
        sel = self.tree_estrategias.selection()
        if not sel:
            messagebox.showwarning("Seleção", "Clique em uma linha antes de aplicar.")
            return
        item = self.tree_estrategias.item(sel)
        vals = item["values"]
        try:
            idx = int(vals[0]) - 1
            est = self.estrategias_atuais[idx]
        except (ValueError, IndexError):
            messagebox.showerror("Erro", "Opção inválida.")
            return
        if est["tipo"] in ["ajuste_pago", "ajuste_pago_com_ajuda"]:
            self.ent_pago.delete(0, tk.END)
            self.ent_pago.insert(0, f"{est['valor_novo_pago']:.2f}")
            self.ent_observacao.delete(0, tk.END)
            self.ent_observacao.insert(0, est["obs"])
            messagebox.showinfo("Solução Aplicada", "Valores ajustados! Painel recalculado.")
            self.atualizar_analise_troco_tempo_real()
        elif est["tipo"] == "forcar_manual":
            self.ent_observacao.delete(0, tk.END)
            self.ent_observacao.insert(0, est["obs"])
            messagebox.showinfo("Liberado", "Pode clicar em 'Confirmar e Registrar Venda'.")

    def tentar_finalizar_venda(self):
        sc = self.ent_cobrado.get().replace(",", ".").strip()
        sp = self.ent_pago.get().replace(",", ".").strip()
        if not sc or not sp:
            messagebox.showerror("Campos Vazios", "Preencha os valores antes de finalizar.")
            return
        try:
            cobrado = float(sc)
            pago    = float(sp)
        except ValueError:
            messagebox.showerror("Erro", "Valores inválidos.")
            return
        if pago < cobrado:
            messagebox.showerror("Valor Insuficiente", "O valor pago é menor que o cobrado.")
            return
        nome = self.ent_nome_paciente.get().strip()
        if not nome:
            messagebox.showerror("Nome Obrigatório", "Digite o nome do paciente.")
            return

        matricula   = self.ent_matricula.get().strip()
        tipo_pac    = self.var_tipo_paciente.get()
        tipo_entr   = self.cb_tipo_entrada.get()
        detalhes    = self.ent_detalhes.get().strip() or "-"
        obs         = self.ent_observacao.get().strip() or "Nenhuma"
        troco       = round(pago - cobrado, 2)
        caixa       = self.obter_saldo_gaveta_atual()
        dict_troco  = {}
        forcar      = False

        if troco > 0:
            ok, _, dict_troco = self.simular_troco(troco, caixa)
            if not ok:
                if any(p in obs.lower() for p in ["manual", "externa", "ajudou"]):
                    forcar = True
                else:
                    if messagebox.askyesno("Falta de Cédulas",
                            f"Gaveta sem combinação exata para R$ {troco:.2f}.\n"
                            "Resolveu manualmente? Sim=forçar registro / Não=voltar."):
                        forcar = True
                        obs += " [Resolvido manualmente]"
                    else:
                        return

        msg = (f"Confirmar registro?\n\nPaciente: {nome}\n"
               f"Procedimento: {tipo_entr}\nCobrado: R$ {cobrado:.2f}\nTroco: R$ {troco:.2f}")
        if messagebox.askyesno("Confirmar Venda", msg):
            if troco > 0 and not forcar and dict_troco:
                for v, q in dict_troco.items():
                    ent = self.inputs_gaveta[v]
                    atual = int(ent.get() if ent.get().strip() else 0)
                    ent.delete(0, tk.END)
                    ent.insert(0, str(max(0, atual - q)))
                self._salvar_estado_gaveta()

            self.cursor.execute("""
                INSERT INTO vendas (data, tipo_paciente, matricula, paciente, tipo_entrada, detalhes, cobrado, pago, troco, observacao)
                VALUES (?,?,?,?,?,?,?,?,?,?)
            """, (datetime.now().strftime("%d/%m/%Y"), tipo_pac, matricula,
                  nome, tipo_entr, detalhes, cobrado, pago, troco, obs))
            self.conn.commit()

            for w in [self.ent_cobrado, self.ent_pago, self.ent_detalhes,
                      self.ent_nome_paciente, self.ent_observacao]:
                w.delete(0, tk.END)
            self.var_tipo_paciente.set("Matriculado")
            self.alternar_tipo_paciente()
            self.lbl_troco_metric.config(text="R$ 0,00", fg=COR["primaria"])
            self.txt_instrucoes_troco.delete("1.0", tk.END)
            for item in self.tree_estrategias.get_children():
                self.tree_estrategias.delete(item)
            self.recalcular_total_gaveta()
            self.atualizar_historico_hoje()
            messagebox.showinfo("✅ Sucesso", "Venda registrada! Tela limpa para o próximo atendimento.")


def formatar_dicionario_notas(d):
    return "\n".join(
        f" → {q}x {'nota' if v >= 2.0 else 'moeda'} de R$ {v:.2f}"
        for v, q in d.items()
    )


if __name__ == "__main__":
    root = tk.Tk()
    app = CaixaClinica(root)
    root.mainloop()