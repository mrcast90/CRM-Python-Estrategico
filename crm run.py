import sqlite3
from datetime import datetime
import os

def inicializar_banco():
    conexao = sqlite3.connect('crm_projeto.db')
    cursor = conexao.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT, email TEXT UNIQUE, empresa TEXT, tag TEXT DEFAULT 'Lead')''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT, id_cliente INTEGER, assunto TEXT, 
        status TEXT DEFAULT 'Aberto', prioridade TEXT, data_abertura TEXT)''')
    conexao.commit()
    conexao.close()

def calcular_tempo_espera(data_abertura):
    try:
        fmt = "%d/%m/%Y %H:%M"
        inicio = datetime.strptime(data_abertura, fmt)
        diferenca = datetime.now() - inicio
        horas = diferenca.seconds // 3600
        minutos = (diferenca.seconds // 60) % 60
        return f"{horas}h {minutos}min" if diferenca.days == 0 else f"{diferenca.days} dias"
    except:
        return "Indefinido"

def exibir_dashboard():
    conn = sqlite3.connect('crm_projeto.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM clientes')
    total_clientes = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM tickets WHERE status = "Aberto"')
    abertos = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM tickets WHERE status = "Concluído"')
    fechados = cursor.fetchone()[0]
    
    print("\n" + "📊 " + "="*12 + " CRM DASHBOARD ESTRATÉGICA " + "="*12)
    print(f"| Clientes: {total_clientes} | Tickets Abertos: {abertos} | Resolvidos: {fechados}")
    print("="*53)
    conn.close()

def menu_principal():
    inicializar_banco()
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        exibir_dashboard()
        
        print("\n[1] Novo Cliente  [2] Novo Ticket  [3] Auditoria SLA")
        print("[4] Concluir Ticket [0] Sair")
        
        opcao = input("\nSelecione uma operação: ")

        if opcao == '1':
            nome = input("Nome: ")
            email = input("Email: ")
            empresa = input("Empresa: ")
            conn = sqlite3.connect('crm_projeto.db')
            cursor = conn.cursor()
            try:
                cursor.execute('INSERT INTO clientes (nome, email, empresa) VALUES (?, ?, ?)', (nome, email, empresa))
                conn.commit()
                print(f"✅ Cliente {nome} cadastrado!")
            except:
                print("❌ Erro: Email já existe.")
            conn.close()
            input("\nEnter para continuar...")

        elif opcao == '2':
            try:
                id_cli = int(input("ID do Cliente: "))
                assunto = input("Assunto: ")
                prioridade = input("Prioridade: ")
                data_hora = datetime.now().strftime("%d/%m/%Y %H:%M")
                conn = sqlite3.connect('crm_projeto.db')
                cursor = conn.cursor()
                cursor.execute('INSERT INTO tickets (id_cliente, assunto, prioridade, data_abertura) VALUES (?, ?, ?, ?)', (id_cli, assunto, prioridade, data_hora))
                conn.commit()
                conn.close()
                print("🎫 Ticket gerado com sucesso!")
            except ValueError:
                print("❌ Erro: Use apenas números para o ID.")
            input("\nEnter para continuar...")

        elif opcao == '3':
            conn = sqlite3.connect('crm_projeto.db')
            cursor = conn.cursor()
            print("\n" + "🔔 FILA DE ATENDIMENTO ATIVA")
            cursor.execute('SELECT id, assunto, data_abertura FROM tickets WHERE status = "Aberto"')
            tickets = cursor.fetchall()
            if not tickets: print("Nenhum ticket pendente.")
            for t in tickets:
                print(f"ID #{t[0]} | {t[1]} | Espera: {calcular_tempo_espera(t[2])}")
            conn.close()
            input("\nEnter para continuar...")

        elif opcao == '4':
            try:
                id_tk = int(input("ID do Ticket para concluir: "))
                conn = sqlite3.connect('crm_projeto.db')
                cursor = conn.cursor()
                cursor.execute('UPDATE tickets SET status = "Concluído" WHERE id = ?', (id_tk,))
                if cursor.rowcount > 0:
                    conn.commit()
                    print(f"✅ Ticket #{id_tk} finalizado!")
                else:
                    print("⚠️ Ticket não encontrado.")
                conn.close()
            except ValueError:
                print("❌ Erro: Digite um ID válido.")
            input("\nEnter para continuar...")

        elif opcao == '0':
            print("Encerrando Sistema...")
            break

if __name__ == "__main__":
    menu_principal()
