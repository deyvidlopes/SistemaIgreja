import sqlite3
import os
import csv

# --- Configuração do Banco de Dados ---
def conectar_banco():
    """Conecta ao banco de dados SQLite (cria o arquivo se não existir)"""
    conn = sqlite3.connect('membros_igreja.db')
    return conn

def criar_tabela():
    """Cria a tabela de membros se ela ainda não existir"""
    conn = conectar_banco()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS membros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT,
            telefone TEXT,
            data_nascimento TEXT,
            ministerio TEXT
        )
    ''')
    conn.commit()
    conn.close()

# --- Funções do Sistema (CRUD) ---

def cadastrar_membro():
    print("\n--- NOVO CADASTRO ---")
    nome = input("Nome completo: ")
    email = input("E-mail: ")
    telefone = input("Telefone (WhatsApp): ")
    nasc = input("Data de Nascimento (DD/MM/AAAA): ")
    ministerio = input("Ministério/Departamento (Ex: Louvor, Infantil, Nenhum): ")

    conn = conectar_banco()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO membros (nome, email, telefone, data_nascimento, ministerio)
            VALUES (?, ?, ?, ?, ?)
        ''', (nome, email, telefone, nasc, ministerio))
        conn.commit()
        print(f"\n✅ Membro {nome} cadastrado com sucesso!")
    except Exception as e:
        print(f"\n❌ Erro ao cadastrar: {e}")
    finally:
        conn.close()

def listar_membros():
    print("\n--- LISTA DE MEMBROS ---")
    conn = conectar_banco()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM membros")
    membros = cursor.fetchall()
    conn.close()

    if not membros:
        print("Nenhum membro cadastrado.")
    else:
        print(f"{'ID':<5} | {'Nome':<25} | {'Ministério':<15} | {'Telefone'}")
        print("-" * 60)
        for m in membros:
            # m[0] é id, m[1] é nome, m[5] é ministério, m[3] é telefone
            print(f"{m[0]:<5} | {m[1]:<25} | {m[5]:<15} | {m[3]}")

def buscar_membro():
    print("\n--- BUSCAR MEMBRO ---")
    nome_busca = input("Digite o nome (ou parte dele): ")
    
    conn = conectar_banco()
    cursor = conn.cursor()
    # O símbolo % permite buscar por partes do nome
    cursor.execute("SELECT * FROM membros WHERE nome LIKE ?", ('%' + nome_busca + '%',))
    resultados = cursor.fetchall()
    conn.close()

    if not resultados:
        print("Nenhum membro encontrado.")
    else:
        for m in resultados:
            print(f"\nID: {m[0]}")
            print(f"Nome: {m[1]}")
            print(f"Email: {m[2]}")
            print(f"Telefone: {m[3]}")
            print(f"Nascimento: {m[4]}")
            print(f"Ministério: {m[5]}")
            print("-" * 20)

def excluir_membro():
    listar_membros()
    print("\n--- EXCLUIR MEMBRO ---")
    try:
        id_membro = int(input("Digite o ID do membro que deseja excluir: "))
        
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM membros WHERE id = ?", (id_membro,))
        
        if cursor.rowcount > 0:
            conn.commit()
            print("\n✅ Membro excluído com sucesso.")
        else:
            print("\n❌ ID não encontrado.")
        conn.close()
    except ValueError:
        print("\n❌ Por favor, digite um número válido.")

# --- Menu Principal ---

def exportar_excel():
    print("\n--- EXPORTAR RELATÓRIO ---")
    conn = conectar_banco()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM membros")
    membros = cursor.fetchall()
    conn.close()

    if not membros:
        print("Não há dados para exportar.")
        return

    # Nome do arquivo que será criado
    nome_arquivo = 'membros_igreja.csv'

    try:
        # 'utf-8-sig' é o segredo para o Excel no Windows aceitar acentos (ç, ã)
        # O delimitador ";" é usado porque o Excel em português prefere ponto e vírgula
        with open(nome_arquivo, 'w', newline='', encoding='utf-8-sig') as arquivo:
            escritor = csv.writer(arquivo, delimiter=';') 
            
            # Escrevendo o cabeçalho (títulos das colunas)
            escritor.writerow(['ID', 'Nome', 'Email', 'Telefone', 'Data Nascimento', 'Ministério'])
            
            # Escrevendo os dados de todos os membros
            escritor.writerows(membros)
            
        print(f"\n✅ Arquivo '{nome_arquivo}' gerado com sucesso!")
        print("Vá até a pasta do projeto e abra ele com o Excel.")
    except Exception as e:
        print(f"❌ Erro ao exportar: {e}")

def menu():
    criar_tabela()
    while True:
        print("\n=== SISTEMA DE GESTÃO DE MEMBROS ===")
        print("1. Cadastrar Membro")
        print("2. Listar Todos")
        print("3. Buscar Membro")
        print("4. Excluir Membro")
        print("5. Exportar para Excel")  # <--- Nova opção
        print("6. Sair")               # <--- Mudou o número
        
        opcao = input("Escolha uma opção: ")

        if opcao == '1':
            cadastrar_membro()
        elif opcao == '2':
            listar_membros()
        elif opcao == '3':
            buscar_membro()
        elif opcao == '4':
            excluir_membro()
        elif opcao == '5':          # <--- Nova verificação
            exportar_excel()
        elif opcao == '6':          # <--- Mudou o número
            print("Saindo do sistema...")
            break
        else:
            print("Opção inválida!")

if __name__ == "__main__":
    menu()