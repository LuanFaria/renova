import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from processa_shp import processar_shapefile

# Configuração do banco
db_config = {
    "dbname": "postgis_34_sample",
    "user": "postgres",
    "password": "postgres",
    "host": "localhost",
    "port": "5432"
}

# Funções
def selecionar_arquivo():
    caminho = filedialog.askopenfilename(
        title="Selecione o shapefile de pontos",
        filetypes=[("Shapefiles", "*.shp")]
    )
    entrada_arquivo.delete(0, tk.END)
    entrada_arquivo.insert(0, caminho)

def executar():
    caminho_shp = entrada_arquivo.get()
    analista = combo_analista.get()
    usina = entrada_usina.get()
    
    if not (caminho_shp and analista and usina):
        messagebox.showerror("Erro", "Preencha todos os campos!")
        return
    
    try:
        processar_shapefile(caminho_shp, analista, usina, db_config)
        messagebox.showinfo("Sucesso", "Processamento concluído com sucesso!")
    except Exception as e:
        messagebox.showerror("Erro", f"Ocorreu um erro: {e}")

# === Interface moderna ===
janela = tk.Tk()
janela.title("Renova")
janela.geometry("450x300")
janela.resizable(False, False)

# Estilo ttk
style = ttk.Style(janela)
style.theme_use("clam")
style.configure("TButton", font=("Arial", 11), padding=6)
style.configure("TLabel", font=("Arial", 11))
style.configure("TEntry", font=("Arial", 11))
style.configure("TCombobox", font=("Arial", 11))

# Frame principal
frame = ttk.Frame(janela, padding=20)
frame.pack(fill="both", expand=True)

# Widgets
ttk.Label(frame, text="Selecione o shapefile:").grid(row=0, column=0, sticky="w")
entrada_arquivo = ttk.Entry(frame, width=40)
entrada_arquivo.grid(row=1, column=0, padx=(0,10), pady=5, sticky="w")
ttk.Button(frame, text="Procurar", command=selecionar_arquivo).grid(row=1, column=1, pady=5)

ttk.Label(frame, text="Nome do analista:").grid(row=2, column=0, sticky="w", pady=(10,0))
combo_analista = ttk.Combobox(frame, values=["Luan Faria", "Victoria Vagner", "João Silva", "Maria Souza"], state="readonly")
combo_analista.grid(row=3, column=0, columnspan=2, sticky="we", pady=5)

ttk.Label(frame, text="Nome da usina:").grid(row=4, column=0, sticky="w", pady=(10,0))
entrada_usina = ttk.Entry(frame, width=40)
entrada_usina.grid(row=5, column=0, columnspan=2, sticky="we", pady=5)

btn_executar = ttk.Button(frame, text="Executar", command=executar)
btn_executar.grid(row=6, column=0, columnspan=2, pady=20, sticky="we")
btn_executar.configure(style="Accent.TButton")

# Personalização do botão "Executar"
style.configure("Accent.TButton", background="#4FAD52", foreground="white", font=("Arial", 12, "bold"))
style.map("Accent.TButton",
          foreground=[('active', 'white')],
          background=[('active', "#05690a")])

janela.mainloop()
