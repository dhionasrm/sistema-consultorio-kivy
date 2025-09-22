import kivy
import datetime
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.lang import Builder
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.switch import Switch

from app.database import conectar_db
from popular_feriados import popular_calendario_anual

kivy.require('2.1.0')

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

# --- CLASSE QUE ESTAVA FALTANDO ---
class AppointmentScreen(Screen):
    def on_enter(self, *args):
        self.carregar_dados_dos_spinners()

    def carregar_dados_dos_spinners(self):
        conn = conectar_db()
        if not conn: return
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, nome, cpf FROM pacientes ORDER BY nome")
        pacientes_db = cursor.fetchall()
        pacientes_map = {f"{row['nome']} (CPF: {row['cpf'] or 'N/A'})": row['id'] for row in pacientes_db}
        self.ids.paciente_spinner.values = list(pacientes_map.keys())
        self.ids.paciente_spinner.pacientes_map = pacientes_map
        cursor.execute("SELECT id, nome FROM medicos ORDER BY nome") # Removido o filtro de vigente
        dentistas = {row['nome']: row['id'] for row in cursor.fetchall()}
        self.ids.dentista_spinner.values = list(dentistas.keys())
        self.ids.dentista_spinner.dentistas_map = dentistas
        cursor.execute("SELECT id, nome FROM procedimentos WHERE vigente = 'S' ORDER BY nome")
        procedimentos = {row['nome']: row['id'] for row in cursor.fetchall()}
        self.ids.procedimento_spinner.values = list(procedimentos.keys())
        self.ids.procedimento_spinner.procedimentos_map = procedimentos
        cursor.close()
        conn.close()

    def salvar_agendamento(self):
        # (O código da função salvar_agendamento continua o mesmo)
        nome_paciente = self.ids.paciente_spinner.text
        nome_dentista = self.ids.dentista_spinner.text
        nome_procedimento = self.ids.procedimento_spinner.text
        if nome_paciente.startswith('Selecione') or nome_dentista.startswith('Selecione') or nome_procedimento.startswith('Selecione'):
            App.get_running_app().show_popup("Atenção", "Por favor, selecione paciente, dentista e procedimento.")
            return
        id_paciente = self.ids.paciente_spinner.pacientes_map[nome_paciente]
        id_dentista = self.ids.dentista_spinner.dentistas_map[nome_dentista]
        id_procedimento = self.ids.procedimento_spinner.procedimentos_map[nome_procedimento]
        data_hora = f"{self.ids.data_input.text} {self.ids.hora_input.text}:00"
        dados_consulta = {'id_paciente': id_paciente, 'id_medico': id_dentista, 'id_procedimento': id_procedimento, 'data_hora': data_hora, 'obs': self.ids.obs_input.text, 'id_situacao': 1}
        sql = "INSERT INTO consultas (id_paciente, id_medico, id_procedimento, data_hora, obs, id_situacao) VALUES (%(id_paciente)s, %(id_medico)s, %(id_procedimento)s, %(data_hora)s, %(obs)s, %(id_situacao)s)"
        conn = conectar_db()
        cursor = conn.cursor()
        try:
            cursor.execute(sql, dados_consulta)
            conn.commit()
            App.get_running_app().show_popup("Sucesso!", "Consulta agendada com sucesso.")
        except Exception as e:
            conn.rollback()
            App.get_running_app().show_popup("Erro", f"Não foi possível agendar.\n\nDetalhe: {e}")
        finally:
            cursor.close()
            conn.close()

class DoctorScheduleScreen(Screen):
    # Mapeia o nome do dia para o número usado no banco de dados
    dias_semana_map = {
        'Domingo': 1, 'Segunda-feira': 2, 'Terça-feira': 3,
        'Quarta-feira': 4, 'Quinta-feira': 5, 'Sexta-feira': 6, 'Sábado': 7
    }
    
    def on_enter(self, *args):
        """Chamado ao entrar na tela, carrega a lista de dentistas."""
        self.carregar_dentistas()
        self.ids.agenda_display_grid.clear_widgets() # Limpa a visualização

    def carregar_dentistas(self):
        conn = conectar_db()
        if not conn: return
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, nome FROM medicos ORDER BY nome")
        medicos_db = cursor.fetchall()
        
        self.medicos_map = {row['nome']: row['id'] for row in medicos_db}
        self.ids.medico_agenda_spinner.values = list(self.medicos_map.keys())
        
        cursor.close()
        conn.close()

    def exibir_agenda_medico(self):
        """Busca e exibe a agenda salva para o dentista selecionado."""
        nome_medico = self.ids.medico_agenda_spinner.text
        if nome_medico == 'Selecione...':
            self.ids.agenda_display_grid.clear_widgets()
            return
            
        id_medico = self.medicos_map[nome_medico]
        
        conn = conectar_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM agenda_medica WHERE id_medico = %s", (id_medico,))
        agenda = cursor.fetchall()
        cursor.close()
        conn.close()
        
        # Prepara a agenda para exibição
        agenda_formatada = {item['dia_semana']: item for item in agenda}
        grid = self.ids.agenda_display_grid
        grid.clear_widgets()

        # Adiciona cabeçalhos
        for header in ['Dia', 'In. Manhã', 'Fim Manhã', 'In. Tarde', 'Fim Tarde']:
            grid.add_widget(Label(text=header, bold=True))

        # Adiciona os horários salvos
        for dia_nome, dia_num in self.dias_semana_map.items():
            grid.add_widget(Label(text=dia_nome))
            if dia_num in agenda_formatada:
                item = agenda_formatada[dia_num]
                grid.add_widget(Label(text=str(item.get('hora_ini_mat', ''))))
                grid.add_widget(Label(text=str(item.get('hora_fim_mat', ''))))
                grid.add_widget(Label(text=str(item.get('hora_ini_vesp', ''))))
                grid.add_widget(Label(text=str(item.get('hora_fim_vesp', ''))))
            else:
                for _ in range(4): grid.add_widget(Label(text='-'))

    def salvar_agenda(self):
        """Salva (insere ou atualiza) o horário de um dia para um dentista."""
        nome_medico = self.ids.medico_agenda_spinner.text
        dia_semana_nome = self.ids.dia_semana_spinner.text

        if nome_medico == 'Selecione...' or dia_semana_nome == 'Selecione...':
            App.get_running_app().show_popup("Atenção", "Selecione um dentista e um dia da semana.")
            return

        id_medico = self.medicos_map[nome_medico]
        dia_semana_num = self.dias_semana_map[dia_semana_nome]

        # Coleta os horários (ou None se estiverem vazios)
        horarios = {
            'hora_ini_mat': self.ids.inicio_manha_input.text or None,
            'hora_fim_mat': self.ids.fim_manha_input.text or None,
            'hora_ini_vesp': self.ids.inicio_tarde_input.text or None,
            'hora_fim_vesp': self.ids.fim_tarde_input.text or None,
        }

        conn = conectar_db()
        cursor = conn.cursor()

        try:
            # Verifica se já existe um registro para este médico e dia
            cursor.execute("SELECT id FROM agenda_medica WHERE id_medico = %s AND dia_semana = %s", (id_medico, dia_semana_num))
            registro_existente = cursor.fetchone()

            if registro_existente:
                # Se existe, faz UPDATE
                sql = """
                    UPDATE agenda_medica SET 
                    hora_ini_mat = %s, hora_fim_mat = %s, 
                    hora_ini_vesp = %s, hora_fim_vesp = %s 
                    WHERE id = %s
                """
                valores = (horarios['hora_ini_mat'], horarios['hora_fim_mat'], 
                           horarios['hora_ini_vesp'], horarios['hora_fim_vesp'], 
                           registro_existente[0])
            else:
                # Se não existe, faz INSERT
                sql = """
                    INSERT INTO agenda_medica 
                    (id_medico, dia_semana, hora_ini_mat, hora_fim_mat, hora_ini_vesp, hora_fim_vesp) 
                    VALUES (%s, %s, %s, %s, %s, %s)
                """
                valores = (id_medico, dia_semana_num, horarios['hora_ini_mat'], horarios['hora_fim_mat'],
                           horarios['hora_ini_vesp'], horarios['hora_fim_vesp'])
            
            cursor.execute(sql, valores)
            conn.commit()
            App.get_running_app().show_popup("Sucesso", "Agenda salva com sucesso!")
            self.exibir_agenda_medico() # Atualiza a visualização

        except Exception as e:
            conn.rollback()
            App.get_running_app().show_popup("Erro", f"Não foi possível salvar a agenda.\n\nDetalhe: {e}")
        finally:
            cursor.close()
            conn.close()

# --- CLASSE PRINCIPAL DA APLICAÇÃO (VERSÃO COM A ROTINA) ---
class MainApp(App):
    def build(self):
        # REMOVEMOS a linha 'self.popup = NotificationPopup()' daqui.
        # O pop-up será criado apenas quando for necessário.
        return Builder.load_file('app/consultorio.kv')

    def on_start(self):
        self.verificar_e_atualizar_feriados()

    def verificar_e_atualizar_feriados(self):
        # (Esta função continua a mesma, sem alterações)
        print("Verificando necessidade de atualizar calendário de feriados...")
        ano_atual = datetime.datetime.now().year
        conn = conectar_db()
        if not conn: return
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT valor FROM parametros WHERE nome_param = 'ano_feriados_carregados'")
            resultado = cursor.fetchone()
            ultimo_ano_executado = int(resultado['valor']) if resultado else 0
            if ano_atual > ultimo_ano_executado:
                print(f"Ano novo detectado ({ano_atual}). Executando script de feriados...")
                sucesso = popular_calendario_anual()
                if sucesso:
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
        """Método centralizado para exibir pop-ups."""
        # --- CORREÇÃO APLICADA AQUI ---
        # Criamos uma NOVA instância do Popup toda vez que o chamamos.
        popup = NotificationPopup(title=title)
        # Agora, o 'ids.message_label' existirá com certeza nesta nova instância.
        popup.ids.message_label.text = message
        popup.open()


if __name__ == '__main__':
    MainApp().run()