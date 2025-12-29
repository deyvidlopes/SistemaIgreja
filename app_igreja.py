import flet as ft
import sqlite3

def main(page: ft.Page):
    page.title = "Gestão de Membros"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window_width = 1000  # Aumentei a largura para caber tudo
    page.window_height = 700
    
    # --- Banco de Dados ---
    def get_conexao():
        return sqlite3.connect('membros_igreja.db')

    def inicializar_banco():
        """Cria a tabela com as colunas CARGO e GRUPO"""
        conn = get_conexao()
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS membros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT,
                telefone TEXT,
                cargo TEXT,
                grupo TEXT
            )
        ''')
        conn.commit()
        conn.close()

    # --- Elementos da Tela (Inputs) ---
    txt_nome = ft.TextField(label="Nome do Membro", width=280)
    txt_email = ft.TextField(label="Email", width=280)
    txt_telefone = ft.TextField(label="Telefone/WhatsApp", width=220) 
    
    # Campo Cargo
    txt_cargo = ft.Dropdown(
        label="Cargo",
        width=220,
        options=[
            ft.dropdown.Option("Membro"),
            ft.dropdown.Option("Aux de Trabalho"),
            ft.dropdown.Option("Diácono"),
            ft.dropdown.Option("Presbítero"),
            ft.dropdown.Option("Evangelista"),
            ft.dropdown.Option("Pastor"),
            ft.dropdown.Option("Criança"),
        ]
    )

    # --- NOVO CAMPO: Grupos ---
    txt_grupo = ft.Dropdown(
        label="Grupos",
        width=280,
        options=[
            ft.dropdown.Option("Família"),
            ft.dropdown.Option("Orquestra"),
            ft.dropdown.Option("SEMADET"),
            ft.dropdown.Option("EBD"),
            ft.dropdown.Option("Senhoras"),
            ft.dropdown.Option("Guerreiros do Rei"),
            ft.dropdown.Option("Adolescentes"),
            ft.dropdown.Option("Unijovem"),
            ft.dropdown.Option("Hora Nona"),
            ft.dropdown.Option("Nenhum"), # Opção extra caso não participe de nada
        ]
    )
    
    # Tabela de Dados (Agora com 6 colunas)
    tabela_membros = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Nome")),
            ft.DataColumn(ft.Text("Telefone")),
            ft.DataColumn(ft.Text("Cargo")),
            ft.DataColumn(ft.Text("Grupo")), # Nova coluna
            ft.DataColumn(ft.Text("Ação")),
        ],
        rows=[]
    )

    # --- Funções ---
    def carregar_dados():
        tabela_membros.rows.clear()
        conn = get_conexao()
        cursor = conn.cursor()
        
        try:
            # Seleciona todos os campos, incluindo o novo GRUPO
            cursor.execute("SELECT id, nome, telefone, cargo, grupo FROM membros")
        except:
            return

        for row in cursor.fetchall():
            # Desempacota os dados (agora são 5 itens)
            # Se o banco estiver vazio ou com erro, usamos valores padrão
            try:
                id_membro, nome, telefone, cargo, grupo = row
            except ValueError:
                # Caso aconteça algum erro de leitura, ignora essa linha
                continue

            if telefone is None: telefone = ""
            if cargo is None: cargo = ""
            if grupo is None: grupo = ""

            tabela_membros.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(nome)),
                        ft.DataCell(ft.Text(telefone)),
                        ft.DataCell(ft.Text(cargo)),
                        ft.DataCell(ft.Text(grupo)), # Mostra o grupo
                        ft.DataCell(
                            ft.ElevatedButton(
                                "Excluir",
                                color="white",
                                bgcolor="red",
                                on_click=lambda e, id_excluir=id_membro: deletar_membro(id_excluir)
                            )
                        ),
                    ]
                )
            )
        conn.close()
        page.update()

    def salvar_membro(e):
        if not txt_nome.value:
            txt_nome.error_text = "Nome obrigatório"
            page.update()
            return

        conn = get_conexao()
        cursor = conn.cursor()
        
        # Inserindo todos os dados
        cursor.execute("""
            INSERT INTO membros (nome, email, telefone, cargo, grupo) 
            VALUES (?, ?, ?, ?, ?)
        """, (txt_nome.value, txt_email.value, txt_telefone.value, txt_cargo.value, txt_grupo.value))
        
        conn.commit()
        conn.close()
        
        # Limpeza dos campos
        txt_nome.value = ""
        txt_email.value = ""
        txt_telefone.value = ""
        txt_cargo.value = None
        txt_grupo.value = None # Limpa o grupo
        txt_nome.error_text = None
        
        page.snack_bar = ft.SnackBar(ft.Text("Membro salvo com sucesso!"), bgcolor="green")
        page.snack_bar.open = True
        carregar_dados()

    def deletar_membro(id_membro):
        conn = get_conexao()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM membros WHERE id = ?", (id_membro,))
        conn.commit()
        conn.close()
        
        page.snack_bar = ft.SnackBar(ft.Text("Membro excluído!"))
        page.snack_bar.open = True
        carregar_dados()

    # --- Layout ---
    btn_salvar = ft.ElevatedButton("Salvar", on_click=salvar_membro, bgcolor="blue", color="white", height=50)

    page.add(
        ft.Text("Gestão de Membros", size=30, weight="bold"),
        
        # Linha 1: Dados Pessoais
        ft.Row([txt_nome, txt_email], alignment=ft.MainAxisAlignment.START),
        
        # Linha 2: Contato e Igreja
        ft.Row([txt_telefone, txt_cargo, txt_grupo], alignment=ft.MainAxisAlignment.START),
        
        # Botão Salvar (Alinhado à direita)
        ft.Container(content=btn_salvar, alignment=ft.Alignment(1, 0), padding=ft.padding.only(right=50)),
        
        ft.Divider(),
        ft.Text("Lista de Membros:", size=20, weight="bold"),
        
        # Tabela (Com rolagem se precisar)
        ft.Column([tabela_membros], scroll=ft.ScrollMode.AUTO, height=400)
    )

    inicializar_banco()
    carregar_dados()

ft.app(target=main)