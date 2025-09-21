import kivy
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.lang import Builder
from kivy.uix.popup import Popup

# Importamos os widgets que usaremos para criar os formulários
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.switch import Switch

from app.database import conectar_db

kivy.require('2.1.0')

# --- DEFINIÇÃO DO POPUP ---
class NotificationPopup(Popup):
    """Popup customizado para exibir mensagens de sucesso ou erro."""
    pass

# --- DEFINIÇÃO DAS TELAS ---

class MenuScreen(Screen):
    """Tela do Menu Principal. A lógica está toda no .kv"""
    pass

class GenericFormScreen(Screen):
    """Uma tela genérica para criar formulários de cadastro."""
    
    def load_form(self, table_name, form_title):
        """Carrega e gera o formulário com base no nome da tabela."""
        self.table_name = table_name
        self.ids.form_title.text = form_title
        self.ids.save_button.text = f"Salvar {form_title.split(' ')[-1]}"
        
        form_grid = self.ids.form_grid
        form_grid.clear_widgets()
        
        self.input_widgets = {}

        conn = conectar_db()
        if not conn:
            form_grid.add_widget(Label(text="Falha na conexão com o banco de dados."))
            return

        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(f"DESCRIBE {self.table_name}")
            colunas = cursor.fetchall()

            for col in colunas:
                nome_coluna = col['Field']
                if nome_coluna.lower() == 'id':
                    continue

                label = Label(text=nome_coluna.replace("_", " ").capitalize())
                form_grid.add_widget(label)

                widget_input = self._create_widget_for_column(col, cursor)

                if widget_input:
                    form_grid.add_widget(widget_input)
                    self.input_widgets[nome_coluna] = widget_input
        
        except Exception as e:
            print(f"Erro ao gerar formulário para '{self.table_name}': {e}")
        finally:
            cursor.close()
            conn.close()

    def _create_widget_for_column(self, column_info, cursor):
        """Cria o widget apropriado para um tipo de coluna do DB."""
        nome_coluna = column_info['Field']
        tipo_coluna = column_info['Type']
        
        # --- LÓGICA CORRIGIDA PARA O CAMPO CPF ---
        if nome_coluna == 'cpf':
            # Cria um TextInput que aceita apenas números
            widget = TextInput(multiline=False, input_filter='int')
            
            # Adiciona um "observador" que limita o texto a 11 caracteres
            def limit_text(instance, value):
                if len(value) > 11:
                    instance.text = value[:11]
            
            # Conecta o observador ao evento 'on_text' do widget
            widget.bind(text=limit_text)
            return widget

        # Lógica que já tínhamos para outros campos especiais
        if nome_coluna == 'id_convenio':
            cursor.execute("SELECT id, nome FROM convenios")
            valores = {row['nome']: row['id'] for row in cursor.fetchall()}
            widget = Spinner(text='Selecione', values=list(valores.keys()))
            widget.convenios_map = valores
            return widget
            
        if 'varchar(1)' in tipo_coluna:
            return Switch(active=True)
            
        if 'int' in tipo_coluna:
            return TextInput(multiline=False, input_filter='int')

        # Widget padrão para todos os outros casos (varchar, text, etc.)
        return TextInput(multiline=False)
    def salvar_dados(self):
        """Coleta, valida e insere os dados no banco de dados."""
        dados_coletados = {}
        # Coleta os dados dos widgets
        for nome_coluna, widget in self.input_widgets.items():
            valor = None
            if isinstance(widget, TextInput):
                valor = widget.text.strip() or None # Converte string vazia para None
            elif isinstance(widget, Switch):
                valor = 'S' if widget.active else 'N'
            elif isinstance(widget, Spinner):
                texto_selecionado = widget.text
                if texto_selecionado != 'Selecione':
                    valor = widget.convenios_map[texto_selecionado]
            
            dados_coletados[nome_coluna] = valor
        
        # Constrói a query SQL dinamicamente para evitar SQL Injection
        colunas = ', '.join(dados_coletados.keys())
        placeholders = ', '.join(['%s'] * len(dados_coletados))
        sql = f"INSERT INTO {self.table_name} ({colunas}) VALUES ({placeholders})"
        valores = list(dados_coletados.values())

        conn = conectar_db()
        if not conn:
            self.show_popup("Erro", "Não foi possível conectar ao banco de dados.")
            return
            
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            conn.commit() # Efetiva a transação
            self.show_popup("Sucesso!", f"{self.ids.form_title.text} salvo com sucesso.")
            # Limpa o formulário após salvar
            for widget in self.input_widgets.values():
                if isinstance(widget, TextInput):
                    widget.text = ""
                elif isinstance(widget, Spinner):
                    widget.text = "Selecione"

        except Exception as e:
            conn.rollback() # Desfaz a transação em caso de erro
            print(f"Erro ao inserir no banco de dados: {e}")
            self.show_popup("Erro de Banco de Dados", f"Não foi possível salvar.\n\nDetalhe: {e}")
        finally:
            cursor.close()
            conn.close()

    def show_popup(self, title, message):
        """Exibe um pop-up com uma mensagem para o usuário."""
        popup = NotificationPopup(title=title)
        popup.ids.message_label.text = message
        popup.open()


# --- CLASSE PRINCIPAL DA APLICAÇÃO ---

class MainApp(App):
    def build(self):
        # A instância do Popup precisa estar acessível globalmente no app
        self.popup = NotificationPopup()
        return Builder.load_file('app/consultorio.kv')

    def show_popup(self, title, message):
        """Método centralizado para exibir pop-ups."""
        self.popup.title = title
        self.popup.ids.message_label.text = message
        self.popup.open()


if __name__ == '__main__':
    # Mude o nome aqui também
    MainApp().run()