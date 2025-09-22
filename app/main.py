# Arquivo: app/main.py

# --- Importações Essenciais ---
import kivy
import datetime # Importa o módulo de data e hora
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.lang import Builder
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.switch import Switch

# --- Importações dos Nossos Módulos ---
from app.database import conectar_db
# Importa a função que preenche os feriados
from popular_feriados import popular_calendario_anual

kivy.require('2.1.0')


# --- Nossas Classes de Widgets e Telas ---

class NotificationPopup(Popup):
    pass

class MenuScreen(Screen):
    pass

class GenericFormScreen(Screen):
    # (O código da GenericFormScreen continua o mesmo, sem alterações)
    def load_form(self, table_name, form_title):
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
        nome_coluna = column_info['Field']
        tipo_coluna = column_info['Type']
        if nome_coluna == 'cpf':
            widget = TextInput(multiline=False, input_filter='int')
            def limit_text(instance, value):
                if len(value) > 11:
                    instance.text = value[:11]
            widget.bind(text=limit_text)
            return widget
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
        return TextInput(multiline=False)

    def salvar_dados(self):
        # (O código da função salvar_dados continua o mesmo, sem alterações)
        dados_coletados = {}
        for nome_coluna, widget in self.input_widgets.items():
            valor = None
            if isinstance(widget, TextInput):
                valor = widget.text.strip() or None
            elif isinstance(widget, Switch):
                valor = 'S' if widget.active else 'N'
            elif isinstance(widget, Spinner):
                texto_selecionado = widget.text
                if texto_selecionado != 'Selecione':
                    valor = widget.convenios_map[texto_selecionado]
            dados_coletados[nome_coluna] = valor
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
            conn.commit()
            self.show_popup("Sucesso!", f"{self.ids.form_title.text} salvo com sucesso.")
            for widget in self.input_widgets.values():
                if isinstance(widget, TextInput):
                    widget.text = ""
                elif isinstance(widget, Spinner):
                    widget.text = "Selecione"
        except Exception as e:
            conn.rollback()
            print(f"Erro ao inserir no banco de dados: {e}")
            self.show_popup("Erro de Banco de Dados", f"Não foi possível salvar.\n\nDetalhe: {e}")
        finally:
            cursor.close()
            conn.close()

    def show_popup(self, title, message):
        popup = NotificationPopup(title=title)
        popup.ids.message_label.text = message
        popup.open()


# --- CLASSE PRINCIPAL DA APLICAÇÃO (VERSÃO COM A ROTINA) ---
class MainApp(App):
    def build(self):
        self.popup = NotificationPopup()
        return Builder.load_file('app/consultorio.kv')

    # --- A LÓGICA QUE ESTAVA FALTANDO ESTÁ AQUI ---
    def on_start(self):
        """Este método é o gatilho que executa na inicialização do app."""
        self.verificar_e_atualizar_feriados()

    def verificar_e_atualizar_feriados(self):
        """Verifica se o calendário de feriados precisa ser atualizado."""
        print("Verificando necessidade de atualizar calendário de feriados...")
        ano_atual = datetime.datetime.now().year
        
        conn = conectar_db()
        if not conn:
            return

        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT valor FROM parametros WHERE nome_param = 'ano_feriados_carregados'")
            resultado = cursor.fetchone()
            ultimo_ano_executado = int(resultado['valor']) if resultado else 0

            if ano_atual > ultimo_ano_executado:
                print(f"Ano novo detectado ({ano_atual}). Executando script de feriados...")
                
                # Chama a função do outro arquivo
                sucesso = popular_calendario_anual()
                
                if sucesso:
                    # Se deu certo, atualiza o parâmetro com o ano atual
                    cursor.execute("UPDATE parametros SET valor = %s WHERE nome_param = 'ano_feriados_carregados'", (str(ano_atual),))
                    conn.commit()
                    print(f"Parâmetro 'ano_feriados_carregados' atualizado para {ano_atual}.")
            else:
                print("Calendário de feriados já está atualizado para o ano corrente.")
        except Exception as e:
            print(f"Ocorreu um erro na rotina de verificação de feriados: {e}")
        finally:
            cursor.close()
            conn.close()

    def show_popup(self, title, message):
        self.popup.title = title
        self.popup.ids.message_label.text = message
        self.popup.open()


if __name__ == '__main__':
    MainApp().run()