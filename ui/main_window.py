from platform_services.folders import abrir_pasta
from app import state
from config.settings import *
import os, time, math, threading, queue, wave
import tkinter as tk
from tkinter import messagebox, filedialog
import serial
import numpy as np
import sounddevice as sd
from config.scales import *
from config.instruments import PRESETS
from app.state import FX_FACTORY, FX_LIMITS, fx_validar, fx_salvar
from hardware.arduino import leitura_serial, indicar_display, codigo_nota
from core.synthesizer import iniciar_orgao, aplicar_preset
from core.audio_engine import abrir_audio
from studio.player import PlayerWav


def main():
    # Estado compartilhado em app.state
    root = tk.Tk()
    root.title("Theremin | Groovy Edition")
    root.geometry(f"940x{min(780, max(480, root.winfo_screenheight()-110))}")
    root.minsize(720, 480)
    BG, PANEL, TILE, ACCENT, FG, MUTED = "#08bce3", "#a0d443", "#b48ae0", "#141414", "#141414", "#141414"
    root.configure(bg=BG)
    import tkinter.font as tkfont
    from PIL import Image, ImageDraw, ImageTk
    # Papel de parede procedural: ondas retro, sem arquivos externos.
    # A mesma textura e recortada para cada superficie azul.
    textura = Image.new("RGB", (1600, 1600), BG)
    arte = ImageDraw.Draw(textura)
    paleta = ("#08bce3", "#f252a1", "#ff9700", "#ffed32", "#a0d443", "#b48ae0")
    for faixa in range(-8, 18):
        pontos = [(x, faixa*105 + 125*math.sin(x/190) + 45*math.sin(x/83))
                  for x in range(-10, 1610, 4)]
        arte.line(pontos, fill=paleta[faixa % len(paleta)], width=108)
    # Reduz o contraste do papel de parede, mantendo os controles vibrantes.
    textura = Image.blend(textura, Image.new("RGB", textura.size, "#fff0ce"), .24)
    def recorte_fundo(widget):
        w, h = widget.winfo_width(), widget.winfo_height()
        if w < 2 or h < 2:
            return None
        x = widget.winfo_rootx()-root.winfo_rootx()
        y = widget.winfo_rooty()-root.winfo_rooty()
        imagem = Image.new("RGB", (w,h))
        tw, th = textura.size
        for dx in range(-(x % tw), w, tw):
            for dy in range(-(y % th), h, th):
                imagem.paste(textura, (dx,dy))
        return ImageTk.PhotoImage(imagem, master=widget)
    def fundo_canvas(canvas):
        canvas.delete("papel_parede")
        canvas._papel = recorte_fundo(canvas)
        if canvas._papel is not None:
            canvas.create_image(canvas.canvasx(0),canvas.canvasy(0),anchor="nw",image=canvas._papel,tags="papel_parede")
            canvas.tag_lower("papel_parede")
    def fundo_frame(frame):
        papel = tk.Label(frame, bd=0, highlightthickness=0)
        papel.place(x=0,y=0,relwidth=1,relheight=1)
        papel.lower()
        def pintar(event=None):
            papel._papel = recorte_fundo(frame)
            if papel._papel is not None:
                papel.configure(image=papel._papel)
        frame.bind("<Configure>", pintar, add="+")
        frame.after_idle(pintar)
        frame._repintar_papel = pintar
    fundo_frame(root)
    def frame_retro(parent):
        frame = tk.Frame(parent, bg=BG)
        fundo_frame(frame)
        return frame
    familias = {f.casefold(): f for f in tkfont.families(root)}
    def fonte(*nomes):
        return next((familias[n.casefold()] for n in nomes if n.casefold() in familias), "Arial")
    corpo = fonte("Trebuchet MS", "Century Gothic", "Verdana")
    titulo_retro = fonte("Hobo Std", "Hobo", "Cooper Black", "Showcard Gothic", "Bookman Old Style", "Georgia")
    root.option_add("*Font", (corpo, 11))
    def label(parent, text="", **kw):
        opts = dict(bg=parent.cget("bg"), fg="#141414" if parent.cget("bg") == BG else FG, anchor="w")
        if parent.cget("bg") == BG and kw.get("fg") in (MUTED, ACCENT):
            kw["fg"] = "#141414"
        opts.update(kw)
        if parent.cget("bg") == BG:
            opts["bg"] = "#fff0ce"
            opts.setdefault("padx", 6)
        return tk.Label(parent, text=text, **opts)

    class BotaoRetro(tk.Canvas):
        def __init__(self, parent, text, command, **kw):
            self.command = command
            self.opts = dict(text=text, bg=TILE, fg=FG, state="normal", font=(corpo, 11, "bold"), height=1, wraplength=0, relief="flat", bd=0)
            self.opts.update(kw)
            self.hover = self.pressed = self.focused = False
            largura = max(112, min(260, tkfont.Font(root=root, font=self.opts["font"]).measure(text)+34))
            super().__init__(parent, bg=parent.cget("bg"), width=largura, height=43 if self.opts["height"]==2 else 35, highlightthickness=0, bd=0, takefocus=1, cursor="hand2")
            self.bind("<Configure>", lambda e: self.desenhar())
            self.bind("<Enter>", lambda e: self.mudar_hover(True))
            self.bind("<Leave>", lambda e: self.mudar_hover(False))
            self.bind("<ButtonPress-1>", self.apertar)
            self.bind("<ButtonRelease-1>", self.soltar)
            self.bind("<FocusIn>", lambda e: self.foco(True))
            self.bind("<FocusOut>", lambda e: self.foco(False))
            self.bind("<space>", self.ativar)
            self.bind("<Return>", self.ativar)
        def configurar(self, **kw):
            self.opts.update(kw)
            if "width" in kw:
                super().configure(width=kw["width"])
            if self.opts["state"] == "disabled":
                self.pressed = False
            super().configure(cursor="arrow" if self.opts["state"] == "disabled" else "hand2", takefocus=int(self.opts["state"] != "disabled"))
            self.desenhar()
        configure = configurar
        config = configurar
        def mudar_hover(self, valor):
            self.hover = valor
            self.desenhar()
        def foco(self, valor):
            self.focused = valor
            self.desenhar()
        def apertar(self, event):
            if self.opts["state"] != "disabled":
                self.focus_set()
                self.pressed = True
                self.desenhar()
        def soltar(self, event):
            executar = self.pressed and 0 <= event.x < self.winfo_width() and 0 <= event.y < self.winfo_height()
            self.pressed = False
            self.desenhar()
            if executar:
                self.ativar()
        def ativar(self, event=None):
            if self.opts["state"] != "disabled":
                self.command()
            return "break"
        def desenhar(self):
            self.delete("all")
            w,h = self.winfo_width(), self.winfo_height()
            if w < 10 or h < 10:
                return
            if self.cget("bg") == BG:
                fundo_canvas(self)
            o = self.opts
            # Renderiza em 4x e reduz com Lanczos para suavizar as curvas.
            escala = 4
            imagem = Image.new("RGBA", (w*escala, h*escala), (0,0,0,0))
            desenho = ImageDraw.Draw(imagem)
            def capsula(x1,y1,x2,y2,cor):
                r = min((y2-y1)/2, (x2-x1)/2)
                desenho.rounded_rectangle(
                    tuple(round(v*escala) for v in (x1,y1,x2,y2)),
                    radius=round(r*escala), fill=cor)
            desativado = o["state"] == "disabled"
            ativo = o["relief"] == "sunken"
            desloc = 2 if self.pressed else 0
            capsula(2,3,w-2,h-1,"#141414")
            capsula(2,1+desloc,w-2,h-3+desloc,"#777777" if desativado else "#ffffff" if self.hover or self.focused or ativo else "#141414")
            capsula(4,3+desloc,w-4,h-5+desloc,"#bcbcbc" if desativado else o["bg"])
            imagem = imagem.resize((w,h), Image.Resampling.LANCZOS)
            self._imagem_botao = ImageTk.PhotoImage(imagem, master=self)
            self.create_image(0,0,anchor="nw",image=self._imagem_botao)
            self.create_text(w/2,(h-4)/2+desloc,text=o["text"],font=o["font"],fill="#141414" if desativado else o["fg"],width=max(20,min(w-24,o["wraplength"] or w-24)),justify="center")
    def action(parent, text, command, **kw):
        return BotaoRetro(parent, text, command, **kw)
    # Gravador fixo no rodape; restante da interface pode rolar.
    rodape = frame_retro(root)
    rodape.pack(side="bottom", fill="x")
    area = frame_retro(root)
    area.pack(side="top", fill="both", expand=True)
    scroll = tk.Scrollbar(area, orient="vertical")
    scroll.pack(side="right", fill="y")
    viewport = tk.Canvas(area, bg=BG, highlightthickness=0, yscrollcommand=scroll.set)
    viewport.pack(side="left", fill="both", expand=True)
    scroll.configure(command=viewport.yview)
    conteudo = frame_retro(viewport)
    janela = viewport.create_window((0, 0), window=conteudo, anchor="nw")
    conteudo.bind("<Configure>", lambda e: viewport.configure(scrollregion=viewport.bbox(janela)), add="+")
    def ajustar_viewport(e):
        viewport.itemconfigure(janela, width=e.width)
        fundo_canvas(viewport)
    viewport.bind("<Configure>", ajustar_viewport)
    # Reposiciona todos os recortes quando a janela ou a rolagem muda.
    pendente_fundo = None
    def repintar_fundo():
        nonlocal pendente_fundo
        pendente_fundo = None
        def visitar(widget):
            if hasattr(widget, "_repintar_papel"):
                widget._repintar_papel()
            if isinstance(widget, tk.Canvas) and widget.cget("bg") == BG:
                fundo_canvas(widget)
            for filho in widget.winfo_children():
                visitar(filho)
        visitar(root)
    def agendar_fundo(event=None):
        nonlocal pendente_fundo
        if pendente_fundo is None:
            pendente_fundo = root.after_idle(repintar_fundo)
    ultima_posicao = None
    def atualizar_scroll(*args):
        nonlocal ultima_posicao
        scroll.set(*args)
        if args != ultima_posicao:
            ultima_posicao = args
            agendar_fundo()
    viewport.configure(yscrollcommand=atualizar_scroll)
    root.bind("<Configure>", lambda e: agendar_fundo() if e.widget is root else None, add="+")
    root.bind("<MouseWheel>", lambda e: viewport.yview_scroll(-int(e.delta/120), "units"), add="+")
    header = frame_retro(conteudo)
    header.pack(fill="x", padx=24, pady=(10,6))
    def arredondado(canvas, x1, y1, x2, y2, r, **kw):
        r = min(r, (x2-x1)/2, (y2-y1)/2)
        return canvas.create_polygon(x1+r,y1,x1+r,y1,x2-r,y1,x2-r,y1,x2,y1,x2,y1+r,x2,y1+r,x2,y2-r,x2,y2-r,x2,y2,x2-r,y2,x2-r,y2,x1+r,y2,x1+r,y2,x1,y2,x1,y2-r,x1,y2-r,x1,y1+r,x1,y1+r,x1,y1, smooth=True, splinesteps=24, **kw)
    def painel_redondo(parent, cor, raio=22, padx=16, pady=8):
        canvas = tk.Canvas(parent, bg=parent.cget("bg"), highlightthickness=0, bd=0)
        interior = tk.Frame(canvas, bg=cor, padx=padx, pady=pady)
        item = canvas.create_window(raio, 5, anchor="nw", window=interior)
        def ajustar(event=None):
            w = canvas.winfo_width()
            h = interior.winfo_reqheight()+10
            canvas.configure(height=h)
            canvas.itemconfigure(item, width=max(1,w-2*raio))
            canvas.delete("fundo")
            arredondado(canvas, 2, 2, max(5,w-2), h-2, raio, fill=cor, outline="#141414", width=2, tags="fundo")
            canvas.tag_lower("fundo")
            if canvas.cget("bg") == BG:
                fundo_canvas(canvas)
        canvas.bind("<Configure>", ajustar)
        interior.bind("<Configure>", ajustar)
        return canvas, interior
    banner = tk.Canvas(header, height=88, bg=BG, highlightthickness=0)
    banner.pack(fill="x")
    def pintar_banner(event):
        banner.delete("all")
        fundo_canvas(banner)
        w = event.width
        arredondado(banner, 2, 2, w-2, 86, 42, fill="#ffed32", outline="#141414", width=2)
        for i, cor in enumerate(("#ff9700", "#f00085", "#a0d443")):
            for lado in (0, 1):
                pts = []
                for x in range(32, max(33,w//2-195), 4):
                    y = 44 + 17*math.sin(x/30 + i*.8)
                    pts.extend((x if lado == 0 else w-x, y))
                if len(pts) >= 4:
                    banner.create_line(*pts, fill=cor, width=5, smooth=True)
        for dx, dy in ((-2,-2),(-2,2),(2,-2),(2,2),(0,-3),(0,3),(-3,0),(3,0)):
            banner.create_text(w/2+dx, 33+dy, text="Theremin", font=(titulo_retro, 36, "bold italic"), fill="#141414")
        banner.create_text(w/2, 33, text="Theremin", font=(titulo_retro, 36, "bold italic"), fill="#f00085")
        banner.create_text(w/2, 67, text="THE GROOVY SOUND MACHINE", font=(corpo, 10, "bold"), fill="#141414")
    banner.bind("<Configure>", pintar_banner)
    hero_canvas, hero = painel_redondo(conteudo, PANEL)
    hero_canvas.pack(fill="x", padx=24)
    preset_text = tk.StringVar()
    label(hero, "INSTRUMENTO ATUAL", fg=MUTED, font=(corpo, 9)).pack(anchor="w")
    label(hero, textvariable=preset_text, font=(corpo, 21, "bold"), fg=ACCENT).pack(anchor="w")
    painel = frame_retro(conteudo)
    painel.pack(fill="x", padx=20, pady=5)
    for c in range(5):
        painel.columnconfigure(c, weight=1, uniform="preset")
    botoes = {}
    stream = None
    thread = None
    arduino = None
    fechando = False

    janela_fx = None
    def abrir_fx():
        nonlocal janela_fx
        if janela_fx is not None and janela_fx.winfo_exists():
            janela_fx.lift(); return
        janela_fx = tk.Toplevel(root)
        j = janela_fx
        j.title("Theremin | Groovy FX")
        j.configure(bg=BG)
        fundo_frame(j)
        j.geometry("760x590")
        j.minsize(650,550)
        titulo_rack = tk.Canvas(j, height=68, bg=BG, highlightthickness=0, bd=0)
        titulo_rack.pack(fill="x", padx=20, pady=8)
        def pintar_titulo_rack(event=None):
            titulo_rack.delete("all")
            fundo_canvas(titulo_rack)
            w = max(10, titulo_rack.winfo_width()); h = 68; q = 4
            im = Image.new("RGBA", (w*q, h*q))
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((2*q, 2*q, (w-3)*q, (h-3)*q), radius=31*q,
                                fill="#ffed32", outline="#141414", width=2*q)
            titulo_rack._placa = ImageTk.PhotoImage(im.resize((w,h), Image.Resampling.LANCZOS), master=titulo_rack)
            titulo_rack.create_image(0, 0, anchor="nw", image=titulo_rack._placa)
            for dx, dy in ((-1,-1),(-1,1),(1,-1),(1,1)):
                titulo_rack.create_text(w/2+dx, h/2+dy, text="Groovy FX", font=(titulo_retro,28,"bold italic"), fill="#141414")
            titulo_rack.create_text(w/2, h/2, text="Groovy FX", font=(titulo_retro,28,"bold italic"), fill="#f00085")
        titulo_rack.bind("<Configure>", pintar_titulo_rack)
        instrumento = tk.StringVar(value=state.PRESET_ATUAL)
        tk.OptionMenu(j,instrumento,*PRESETS).pack(fill="x",padx=20)
        rack = frame_retro(j)
        rack.pack(fill="both",expand=True,padx=16,pady=8)
        variaveis = {}; desenhos = {}; carregando = False
        def persistir():
            try: fx_salvar()
            except OSError as e: messagebox.showerror("Groovy FX",str(e),parent=j)
        def alterar(k,v):
            # Estado compartilhado em app.state
            if carregando: return
            n = instrumento.get()
            state.fx_banco[n] = dict(state.fx_banco[n], **{k:float(v)})
            if n == state.PRESET_ATUAL: state.fx_alvo = state.fx_banco[n].copy()
            if k in desenhos: desenhos[k]()
        def carregar(*args):
            nonlocal carregando
            carregando = True
            for k,var in variaveis.items(): var.set(state.fx_banco[instrumento.get()][k])
            carregando = False
            for fn in desenhos.values(): fn()
        for i,(k,nome,cor) in enumerate(zip(("reverb","delay","chorus","drive","volume"),("Reverb","Delay","Chorus","Drive","Volume"),("#f252a1","#08bce3","#a0d443","#ff9700","#b48ae0"))):
            f = frame_retro(rack); f.grid(row=0,column=i,sticky="nsew",padx=4,pady=8)
            rack.columnconfigure(i,weight=1)
            titulo_fx=tk.Canvas(f,width=110,height=28,bg=BG,highlightthickness=0)
            titulo_fx.pack()
            def pintar_titulo(e=None,c=titulo_fx,n=nome):
                c.delete("all"); fundo_canvas(c)
                im=Image.new("RGBA",(440,112)); d=ImageDraw.Draw(im)
                d.rounded_rectangle((4,4,436,108),radius=48,fill="#fff0ce",outline="#141414",width=4)
                c._placa=ImageTk.PhotoImage(im.resize((110,28),Image.Resampling.LANCZOS),master=c)
                c.create_image(0,0,anchor="nw",image=c._placa)
                c.create_text(55,14,text=n,font=(corpo,12,"bold"),fill="#141414")
            titulo_fx.bind("<Configure>",pintar_titulo)
            var = tk.DoubleVar(); variaveis[k]=var
            c = tk.Canvas(f,width=100,height=112,bg=BG,highlightthickness=0); c.pack()
            def desenhar(c=c,var=var,cor=cor):
                c.delete("all"); fundo_canvas(c)
                v=var.get(); a=math.radians(225-270*v)
                q=4
                im=Image.new("RGBA",(100*q,112*q)); d=ImageDraw.Draw(im)
                def oval(x,y,r,fill,outline=None,width=1):
                    d.ellipse(tuple(round(z*q) for z in (x-r,y-r,x+r,y+r)),fill=fill,outline=outline,width=width*q)
                def line(points,fill,width):
                    d.line([(round(x*q),round(y*q)) for x,y in points],fill=fill,width=width*q)
                for t in range(11):
                    ang=math.radians(225-27*t)
                    line([(50+r*math.cos(ang),46-r*math.sin(ang)) for r in (39,44)],cor if t<=v*10 else "#51464a",2)
                oval(50,48,35,"#30252e")
                oval(50,46,35,"#181318","#fff0ce",1)
                oval(50,46,30,cor,"#141414",2)
                for t in range(32):
                    ang=t*math.tau/32
                    line([(50+r*math.cos(ang),46+r*math.sin(ang)) for r in (26,29)],"#30252e",1)
                oval(50,46,24,cor,"#fff0ce",1)
                oval(50,46,19,cor,"#30252e",1)
                line([(50+r*math.cos(a),46-r*math.sin(a)) for r in (12,23)],"#141414",4)
                d.rounded_rectangle((20*q,91*q,80*q,111*q),radius=10*q,fill="#fff0ce",outline="#141414",width=q)
                c._knob=ImageTk.PhotoImage(im.resize((100,112),Image.Resampling.LANCZOS),master=c)
                c.create_image(0,0,anchor="nw",image=c._knob)
                c.create_text(50,101,text=f"{v*100:.0f}%",fill="#141414",font=(corpo,11,"bold"))
            desenhos[k]=desenhar
            c.bind("<Configure>",lambda e,fn=desenhar:fn(),add="+")
            def inicio(e,c=c,var=var): c._inicio=(e.y,var.get())
            def arrastar(e,c=c,var=var,k=k):
                y,v=c._inicio; var.set(max(0,min(1,v+(y-e.y)/120))); alterar(k,var.get())
            c.bind("<Button-1>",inicio); c.bind("<B1-Motion>",arrastar); c.bind("<ButtonRelease-1>",lambda e:persistir())
            action(f,"ON / OFF",lambda k=k,var=var:(var.set(0 if var.get()>0 else FX_FACTORY[k] or .25),alterar(k,var.get()),persistir()),bg=cor).pack()
        avancado=frame_retro(rack); avancado.grid(row=1,column=0,columnspan=5,sticky="ew",padx=10)
        for i,(k,nome) in enumerate((("room","Reverb room"),("damp","Damping"),("time","Delay (s)"),("feedback","Feedback"),("speed","Chorus speed"),("depth","Chorus depth"))):
            lo,hi=FX_LIMITS[k]; var=tk.DoubleVar(); variaveis[k]=var
            sc=tk.Canvas(avancado,height=66,width=180,bg=BG,highlightthickness=0)
            sc.grid(row=i//3,column=i%3,sticky="ew",padx=6,pady=3); avancado.columnconfigure(i%3,weight=1)
            def pintar_slider(c=sc,var=var,lo=lo,hi=hi,nome=nome):
                c.delete("all"); fundo_canvas(c); w=max(40,c.winfo_width()); q=4
                im=Image.new("RGBA",(w*q,66*q)); d=ImageDraw.Draw(im)
                d.rounded_rectangle((4,4,w*q-4,260),radius=64,fill="#fff0ce",outline="#141414",width=4)
                x=18+(w-36)*max(0,min(1,(var.get()-lo)/(hi-lo)))
                d.rounded_rectangle((18*q,40*q,(w-18)*q,48*q),radius=16,fill="#b48ae0")
                d.ellipse(((x-9)*q,35*q,(x+9)*q,53*q),fill="#f252a1",outline="#141414",width=4)
                c._slider=ImageTk.PhotoImage(im.resize((w,66),Image.Resampling.LANCZOS),master=c)
                c.create_image(0,0,anchor="nw",image=c._slider)
                c.create_text(w/2,20,text=f"{nome}: {var.get():.2f}",font=(corpo,10,"bold"),fill="#141414")
            desenhos[k]=pintar_slider
            sc.bind("<Configure>",lambda e,fn=pintar_slider:fn())
            def mover_slider(e,c=sc,var=var,k=k,lo=lo,hi=hi):
                t=max(0,min(1,(e.x-18)/max(1,c.winfo_width()-36)))
                var.set(round(lo+t*(hi-lo),2)); alterar(k,var.get())
            sc.bind("<Button-1>",mover_slider); sc.bind("<B1-Motion>",mover_slider)
            sc.bind("<ButtonRelease-1>",lambda e:persistir())
        def aplicar(d):
            # Estado compartilhado em app.state
            n=instrumento.get(); state.fx_banco[n]=d.copy()
            if n==state.PRESET_ATUAL: state.fx_alvo=d.copy()
            carregar(); persistir()
        from tkinter import simpledialog
        def salvar_preset():
            nome=simpledialog.askstring("Preset","Nome do preset:",parent=j)
            if nome: state.fx_presets[nome]=state.fx_banco[instrumento.get()].copy(); persistir()
        def carregar_preset():
            nome=simpledialog.askstring("Presets disponíveis", "\n".join(state.fx_presets) or "Nenhum preset salvo",parent=j)
            if nome in state.fx_presets: aplicar(state.fx_presets[nome])
        linha=frame_retro(j); linha.pack(fill="x",padx=16,pady=8)
        for txt,fn,cor in (("Salvar preset",salvar_preset,"#f252a1"),("Carregar preset",carregar_preset,"#a0d443"),("Reset FX",lambda:aplicar(FX_FACTORY),"#ff9700")):
            action(linha,txt,fn,bg=cor).pack(side="left",expand=True,fill="x",padx=4)
        instrumento.trace_add("write",carregar); carregar()
        j.bind("<Configure>",lambda e: agendar_fundo() if e.widget is j else None,add="+")
        agendar_fundo()
        j.protocol("WM_DELETE_WINDOW",lambda:(persistir(),j.destroy()))
    action(hero,"Groovy FX",abrir_fx,bg="#f252a1").pack(anchor="e")

    def atualizar_botoes():
        preset_text.set(state.PRESET_ATUAL)
        for i, (nome, botao) in enumerate(botoes.items()):
            cor = ("#f252a1", "#ff9700", "#ffed32", "#a0d443", "#b48ae0")[i % 5]
            ativo = nome == state.PRESET_ATUAL
            botao.configure(bg="#ffffff" if ativo else cor, fg="#141414" if ativo else FG,
                            relief="sunken" if ativo else "raised", bd=2)

    def selecionar(nome):
        nonlocal stream
        if state.player_wav is not None:
            return
        if fechando or stream is None:
            return
        if nome == state.PRESET_ATUAL:
            indicar_display(str(tuple(PRESETS).index(nome)))
            return
        anterior = state.PRESET_ATUAL
        try:
            stream.stop()
            aplicar_preset(nome)
            stream.start()
        except Exception as erro:
            try:
                aplicar_preset(anterior)
                stream.start()
            except Exception as restauracao:
                messagebox.showerror("Theremin", f"{erro}\nFalha ao restaurar: {restauracao}")
                fechar()
                return
            messagebox.showerror("Instrumento indisponivel", str(erro))
        atualizar_botoes()
        indicar_display(str(tuple(PRESETS).index(state.PRESET_ATUAL)))

    def fechar():
        nonlocal fechando
        if fechando:
            return
        fechando = True
        state.encerrar.set()
        if stream is not None:
            try:
                stream.stop()
            finally:
                stream.close()
        state.gravador.aguardar()
        if thread is not None:
            thread.join(timeout=1.0)
        if arduino is not None:
            try:
                arduino.write(b"-")
            except serial.SerialException:
                pass
            arduino.close()
        if state.synth is not None:
            state.synth.delete()
        root.destroy()

    def verificar():
        if state.encerrar.is_set() or (stream is not None and not stream.active):
            messagebox.showerror("Theremin", state.erro_serial or state.erro_audio or "Audio interrompido.")
            fechar()
        elif not fechando:
            root.after(150, verificar)

    for i, nome in enumerate(PRESETS):
        botao = action(painel, nome, lambda n=nome: selecionar(n),
                       font=(corpo, 11, "bold"), height=2, wraplength=140)
        botao.grid(row=i//5, column=i%5, sticky="nsew", padx=4, pady=4)
        botoes[nome] = botao
    label(conteudo, "CONFIGURAÇÃO MUSICAL", fg=MUTED, font=(corpo, 10, "bold")).pack(anchor="w", padx=24)
    controles = frame_retro(conteudo)
    controles.pack(fill="x", padx=24, pady=5)
    tonica = tk.StringVar(value="A")
    modo = tk.StringVar(value="Menor")
    tipo = tk.StringVar(value="Pentatônica")
    resumo = tk.StringVar()
    grego = tk.IntVar(value=6)
    nome_grego = tk.StringVar()
    ajustando = False
    menu_aberto = False
    candidato_grego = 1
    menus_config = []

    def mudar_escala(*args):
        # Estado compartilhado em app.state
        state.ESCALA_ATUAL = gerar_escala(tonica.get(), modo.get(), tipo.get(), grego.get())
        resumo.set(" · ".join(CLASSES[n % 12] for n in state.ESCALA_ATUAL[:(len(state.ESCALA_ATUAL)-1)//2]))
        nome_grego.set(MODOS_GREGOS[grego.get()][0] if tipo.get() == "Grega" else "")

    def grupo_grego(numero):
        return "Maior" if numero in GRUPOS_GREGOS["Maior"] else "Menor"

    def mostrar_menu():
        nome_grego.set(f"Selecionar: {MODOS_GREGOS[candidato_grego][0]}")
        indicar_display(str(candidato_grego), permanente=True)

    def alternar_menu():
        nonlocal menu_aberto, candidato_grego, ajustando
        if not menu_aberto:
            candidato_grego = grego.get() if tipo.get() == "Grega" else (1 if modo.get() == "Maior" else 6)
            menu_aberto = True
            for widget in (*menus_config, *botoes.values()):
                widget.configure(state="disabled")
            botao_menu.configure(text="Confirmar modo")
            botao_proximo.configure(state="normal")
            mostrar_menu()
        else:
            menu_aberto = False
            ajustando = True
            grego.set(candidato_grego)
            modo.set(grupo_grego(candidato_grego))
            tipo.set("Grega")
            ajustando = False
            mudar_escala()
            for widget in (*menus_config, *botoes.values()):
                widget.configure(state="normal")
            botao_menu.configure(text="Modos gregos")
            botao_proximo.configure(state="disabled")
            indicar_display(str(grego.get()))

    def proximo_grego():
        nonlocal candidato_grego
        if menu_aberto:
            candidato_grego = candidato_grego % 7 + 1
            mostrar_menu()

    status_gravacao = tk.StringVar(value="Gravacao: parada")
    inicio_rec = None
    duracao_rec = 0.0
    timer_rec = tk.StringVar(value="00:00:00")
    def atualizar_timer():
        if fechando:
            return
        segundos = int(state.player_wav.pos / SAMPLE_RATE if state.player_wav is not None else (time.monotonic() - inicio_rec if inicio_rec is not None else duracao_rec))
        h, resto = divmod(segundos, 3600)
        m, seg = divmod(resto, 60)
        timer_rec.set(f"{h:02d}:{m:02d}:{seg:02d}")
        root.after(100, atualizar_timer)


    def alternar_gravacao():
        nonlocal inicio_rec, duracao_rec
        if state.player_wav is not None:
            return
        if menu_aberto or fechando or stream is None:
            return
        if state.gravador.fila is not None:
            duracao_rec = time.monotonic() - inicio_rec if inicio_rec is not None else 0.0
            inicio_rec = None
            rec_botao.configure(text="Salvando...", state="disabled")
            rec_luz.configure(fg=MUTED)
            state.gravador.parar()
            status_gravacao.set("Salvando WAV...")
        elif state.gravador.worker is not None and state.gravador.worker.is_alive():
            return
        else:
            try:
                state.gravador.iniciar()
                inicio_rec = time.monotonic()
                duracao_rec = 0.0
                rec_botao.configure(text="■  Parar e salvar", bg="#ff463c")
                rec_luz.configure(fg="#d00035")
                status_gravacao.set("REC — Gravando")
                indicar_display("r")
            except Exception as erro:
                messagebox.showerror("Gravacao", str(erro))

    def processar_botoes():
        nonlocal arquivo_player
        if fechando:
            return
        while True:
            try:
                caminho, erro, perdas = state.gravador.resultados.get_nowait()
            except queue.Empty:
                break
            rec_botao.configure(text="●  Gravar", bg="#f252a1", state="normal")
            if erro:
                status_gravacao.set("Erro ao salvar: " + erro)
            else:
                arquivo_player = caminho
                status_gravacao.set("Salvo: " + caminho.name + (f" (perda: {perdas} frames)" if perdas else ""))
                if not menu_aberto:
                    indicar_display("S")
        for _ in range(16):
            try:
                botao = state.eventos_botoes.get_nowait()
            except queue.Empty:
                break
            if botao == 116:
                alternar_menu()
                continue
            if menu_aberto:
                if botao == 16:
                    proximo_grego()
                continue
            if botao == 112:
                alternar_gravacao()
            elif 1 <= botao <= 10:
                selecionar(tuple(PRESETS)[botao - 1])
            elif botao in (11, 12):
                passo = -1 if botao == 11 else 1
                tonica.set(CLASSES[(CLASSES.index(tonica.get()) + passo) % 12])
            elif botao in (13, 14):
                modo.set("Maior" if botao == 13 else "Menor")
            elif botao in (15, 16):
                tipo.set("Pentatônica" if botao == 15 else "Diatônica")
        if not fechando:
            root.after(10, processar_botoes)

    for coluna, (titulo, var, opcoes) in enumerate((
        ("Tonalidade", tonica, CLASSES),
        ("Modo", modo, ("Maior", "Menor")),
        ("Escala", tipo, ("Pentatônica", "Diatônica", "Grega")),
    )):
        controles.columnconfigure(coluna, weight=1)
        label(controles, titulo.upper(), fg=MUTED).grid(row=0, column=coluna)
        popup = tk.Menu(controles, tearoff=False, bg=TILE, fg=FG, activebackground="#ff9700", activeforeground=FG, font=(corpo, 11))
        for opcao in opcoes:
            popup.add_command(label=opcao, command=lambda v=var, o=opcao: v.set(o))
        def abrir_popup(p=popup, referencia=None):
            try:
                p.tk_popup(referencia.winfo_rootx(), referencia.winfo_rooty()+referencia.winfo_height())
            finally:
                p.grab_release()
        menu = action(controles, var.get()+"  ▾", lambda: None, bg=("#f252a1", "#a0d443", "#b48ae0")[coluna])
        menu.command = lambda p=popup, b=menu: abrir_popup(p, b)
        var.trace_add("write", lambda *a, v=var, b=menu: b.configure(text=v.get()+"  ▾"))
        menu.grid(row=1, column=coluna, sticky="ew", padx=3)
        menus_config.append(menu)
        def atualizar_escala(*args, v=var, c=coluna):
            nonlocal ajustando
            if ajustando:
                return
            if tipo.get() == "Grega":
                ajustando = True
                modo.set(grupo_grego(grego.get()))
                ajustando = False
            mudar_escala()
            if c == 0:
                indicar_display(codigo_nota(v.get()))
            elif c == 1:
                indicar_display("L" if v.get() == "Maior" else "R")
            else:
                indicar_display(str(grego.get()) if v.get() == "Grega" else "P" if v.get() == "Pentatônica" else "T")
        var.trace_add("write", atualizar_escala)
    painel_grego = frame_retro(conteudo)
    painel_grego.pack(fill="x", padx=24, pady=4)
    botao_menu = action(painel_grego, "Modos gregos", alternar_menu)
    botao_menu.pack(side="left")
    label(painel_grego, textvariable=nome_grego, fg=ACCENT).pack(side="left", padx=12, fill="x", expand=True)
    botao_proximo = action(painel_grego, "Próximo  ›", proximo_grego, state="disabled")
    botao_proximo.pack(side="right")
    label(conteudo, textvariable=resumo, fg=ACCENT, font=(corpo, 12)).pack(anchor="w", padx=24, pady=5)
    recorder_canvas, recorder = painel_redondo(rodape, PANEL, raio=24, pady=5)
    recorder_canvas.pack(fill="x", padx=12, pady=3)
    label(recorder, "GROOVY RECORDER  /  WAV", fg=MUTED, font=(corpo, 10, "bold")).pack(anchor="w")
    rec_body = tk.Frame(recorder, bg=PANEL)
    rec_body.pack(fill="x")
    rec_controls = tk.Frame(rec_body, bg=PANEL)
    rec_controls.pack(side="left", fill="both", expand=True)
    rec_visual = tk.Frame(rec_body, bg=PANEL)
    rec_visual.pack(side="right", fill="both", expand=True, padx=(10, 0))
    visor = tk.Canvas(rec_visual, width=270, height=43, bg=PANEL, highlightthickness=0, bd=0)
    visor.pack(fill="x", pady=(0, 5))
    espectro = tk.Canvas(rec_visual, bg=PANEL, height=100, width=270,
                         highlightthickness=0, bd=0)
    espectro.pack(fill="x")

    def fundo_visor(canvas, cor, raio):
        w, h = canvas.winfo_width(), canvas.winfo_height()
        if w < 5 or h < 5:
            return
        escala = 4
        imagem = Image.new("RGBA", (w*escala, h*escala), (0,0,0,0))
        desenho = ImageDraw.Draw(imagem)
        desenho.rounded_rectangle((escala, escala, (w-1)*escala-1, (h-1)*escala-1),
                                  radius=min(raio, (h-2)/2, (w-2)/2)*escala, fill=cor)
        canvas._fundo_visor = ImageTk.PhotoImage(imagem.resize((w,h), Image.Resampling.LANCZOS), master=canvas)
        canvas.delete("fundo_visor")
        canvas.create_image(0, 0, anchor="nw", image=canvas._fundo_visor, tags="fundo_visor")
        canvas.tag_lower("fundo_visor")

    digitos = visor.create_text(135, 21, text=timer_rec.get(), font=("Consolas", 22, "bold"), fill="#ffed32")
    def ajustar_visor(event):
        fundo_visor(visor, "#141414", 21)
        visor.coords(digitos, event.width/2, event.height/2)
    visor.bind("<Configure>", ajustar_visor)
    espectro.bind("<Configure>", lambda e: fundo_visor(espectro, "#18131e", 24))
    timer_rec.trace_add("write", lambda *args: visor.itemconfigure(digitos, text=timer_rec.get()))
    rec_luz = label(rec_controls, "● REC", fg=MUTED, font=(corpo, 12, "bold"))
    rec_luz.pack(anchor="w")
    label(rec_controls, textvariable=status_gravacao, fg=MUTED, wraplength=350).pack(anchor="w")
    rec_actions = tk.Frame(rec_controls, bg=PANEL)
    rec_actions.pack(fill="x", pady=(3,0))
    rec_botao = action(rec_actions, "●  Gravar", alternar_gravacao, bg="#f252a1")
    rec_botao.configure(width=165)
    rec_botao.pack(side="left")
    def abrir_gravacoes():
        try:
            pasta = BASE_DIR / "gravacoes"
            pasta.mkdir(exist_ok=True)
            abrir_pasta(pasta)
        except Exception as erro:
            messagebox.showerror("Gravações", str(erro))
    action(rec_actions, "Abrir gravações", abrir_gravacoes).pack(side="left", padx=8)
    arquivo_player = max((BASE_DIR / "gravacoes").glob("Theremin_*.wav"), default=None, key=lambda p: p.name)
    def escolher_gravacao():
        nonlocal arquivo_player
        if state.gravador.fila is not None or (state.gravador.worker and state.gravador.worker.is_alive()):
            return
        pasta = BASE_DIR / "gravacoes"
        pasta.mkdir(exist_ok=True)
        caminho = filedialog.askopenfilename(parent=root, initialdir=str(pasta), filetypes=[("Gravações WAV", "*.wav")])
        if caminho:
            parar_player()
            arquivo_player = Path(caminho)
            status_gravacao.set(arquivo_player.name)

    def parar_player():
        # Estado compartilhado em app.state
        if state.player_wav is None:
            return
        state.player_wav = None
        play_botao.configure(text="▶ Play")
        rec_botao.configure(state="normal")
        if arquivo_player is not None:
            status_gravacao.set(arquivo_player.name)

    def tocar_player():
        # Estado compartilhado em app.state
        nonlocal arquivo_player
        if fechando or stream is None or state.gravador.fila is not None or (state.gravador.worker and state.gravador.worker.is_alive()):
            return
        if state.player_wav is not None:
            state.player_wav.pausado = not state.player_wav.pausado
            play_botao.configure(text="▶ Play" if state.player_wav.pausado else "Ⅱ Pausar")
            return
        if arquivo_player is None:
            escolher_gravacao()
        if arquivo_player is None:
            return
        try:
            with wave.open(str(arquivo_player), "rb") as wav:
                if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (2, 2, SAMPLE_RATE):
                    raise ValueError("Selecione uma gravação Theremin: WAV estéreo, 16 bit, 48 kHz.")
                audio = np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2").reshape(-1, 2).astype(np.float32) / 32768
            if not len(audio):
                raise ValueError("Gravação vazia.")
            state.player_wav = PlayerWav(audio)
            play_botao.configure(text="Ⅱ Pausar")
            rec_botao.configure(state="disabled")
            status_gravacao.set("PLAY — " + arquivo_player.name)
        except Exception as erro:
            messagebox.showerror("Reprodução", str(erro))

    player_actions = tk.Frame(rec_controls, bg=PANEL)
    player_actions.pack(fill="x", pady=(3,0))
    play_botao = action(player_actions, "▶ Play", tocar_player, bg="#a0d443")
    play_botao.pack(side="left", padx=(0,3))
    action(player_actions, "■ Stop", parar_player, bg="#ff9700").pack(side="left", padx=3)
    action(player_actions, "Escolher WAV", escolher_gravacao, bg="#ffed32").pack(side="left", padx=3)
    def verificar_player():
        if fechando:
            return
        if state.player_wav is not None and state.player_wav.finalizado:
            parar_player()
        root.after(100, verificar_player)
    root.after(100, verificar_player)
    label(rec_controls, "48 kHz  /  16 bit  /  Stereo", fg=MUTED).pack(anchor="w")
    # FFT e desenho executados apenas na thread da interface (~25 Hz).
    janela_fft = np.hanning(len(state.espectro_audio.buffer))
    freq_fft = np.fft.rfftfreq(len(janela_fft), 1 / SAMPLE_RATE)
    limites = np.geomspace(20, 20000, 41)
    bandas = [np.flatnonzero((freq_fft >= a) & (freq_fft < b))
              for a, b in zip(limites[:-1], limites[1:])]
    niveis = np.zeros(40)
    ultima_amostra = -1
    cores_fft = ("#f00085", "#ff9700", "#ffed32", "#a0d443", "#08bce3", "#b48ae0")
    barras = [espectro.create_rectangle(0, 0, 0, 0, width=0,
               fill=cores_fft[min(5, i*6//40)]) for i in range(40)]
    marcas = [(f, espectro.create_text(0, 0, text=t, fill="#ded5e6", font=(corpo, 8)))
              for f,t in [(20,"20 Hz"),(100,"100"),(500,"500"),(2000,"2k"),(8000,"8k"),(20000,"20k")]]
    espectro.create_text(20, 12, anchor="w", text="LIVE SPECTRUM", fill="#ffed32", font=(corpo, 8, "bold"))
    def atualizar_espectro():
        nonlocal ultima_amostra
        if fechando:
            return
        alvo = np.zeros(40)
        total = state.espectro_audio.total
        if total != ultima_amostra:
            dados = state.espectro_audio.amostra()
            if dados is not None:
                ultima_amostra = total
                mag = np.abs(np.fft.rfft(dados * janela_fft)) * (2 / janela_fft.sum())
                for i, bins in enumerate(bandas):
                    if bins.size:
                        pico = mag[bins].max()
                    else:
                        centro = math.sqrt(limites[i]*limites[i+1])
                        pico = np.interp(centro, freq_fft, mag)
                    alvo[i] = np.clip((20*np.log10(max(pico, 1e-9))+72)/72, 0, 1)
        niveis[:] = np.maximum(alvo, niveis * .82)
        w = max(30, espectro.winfo_width())
        h = max(40, espectro.winfo_height())
        esquerda, direita = 22, w-22
        base = h-22
        passo = (direita-esquerda)/40
        for i, barra in enumerate(barras):
            x = esquerda+i*passo
            espectro.coords(barra, x, base-max(1, niveis[i]*(base-25)), x+max(1, passo-2), base)
        for f, marca in marcas:
            x = esquerda + math.log(f/20)/math.log(1000)*(direita-esquerda)
            espectro.coords(marca, max(22,min(w-22,x)), h-12)
        root.after(40, atualizar_espectro)
    root.after(40, atualizar_espectro)
    label(rodape, "ARDUINO  /  " + PORTA + "     •     S12: REC     •     S16: MODOS GREGOS", fg=MUTED, font=(corpo, 9)).pack(anchor="w", padx=24, pady=4)
    atualizar_timer()
    mudar_escala()
    atualizar_botoes()
    root.protocol("WM_DELETE_WINDOW", fechar)
    try:
        iniciar_orgao()
        arduino = serial.serial_for_url(PORTA, BAUD_RATE, timeout=.002, write_timeout=.05)
        time.sleep(2)
        arduino.reset_input_buffer()
        thread = threading.Thread(target=leitura_serial, args=(arduino,), daemon=True)
        thread.start()
        stream, _, _ = abrir_audio()
        root.after(150, verificar)
        root.after(10, processar_botoes)
        root.mainloop()
    except Exception as erro:
        messagebox.showerror("Theremin", str(erro))
    finally:
        fechar()

