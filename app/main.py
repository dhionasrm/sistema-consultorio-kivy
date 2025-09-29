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
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button

# Supondo que você tenha um arquivo app/database.py para a conexão
from app.database import conectar_db

kivy.require('2.1.0')

# REMOVA a classe NotificationPopup e use popups programáticos

class MenuScreen(Screen):
    pass

class GenericFormScreen(Screen):
    def load_form(self, table_name, form_title):
        self.table_name = table_name
        self.ids.form_title.text = form_title
        self.ids.save_button.text = f"Salvar {form_title.split(' ')[-1]}"
        form_grid = self.ids.form_grid
        form_grid.clear_widgets()
        self.input_widgets = {}
        conn = conectar_db()
        if not conn:
            self.show_popup("Erro", "Falha na conexão com o banco de dados.")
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
            self.show_popup("Erro de Banco de Dados", f"Não foi possível carregar o formulário: {e}")
        finally:
            cursor.close()
            conn.close()

    def _create_widget_for_column(self, column_info, cursor):
        nome_coluna = column_info['Field']
        if nome_coluna == 'id_convenio':
            try:
                cursor.execute("SELECT id, nome FROM convenios WHERE vigente = 'S'")
                valores = {row['nome']: row['id'] for row in cursor.fetchall()}
                spinner = Spinner(text='Selecione', values=list(valores.keys()))
                spinner.convenios_map = valores # Atributo customizado para guardar o mapeamento
                return spinner
            except Exception as e:
                print(f"Erro ao carregar convênios: {e}")
                return Label(text="Erro ao carregar")
       
        # O tipo 'varchar(1)' é usado para colunas 'vigente'
        if 'varchar(1)' in column_info['Type']:
            return Switch(active=True)
       
        if 'int' in column_info['Type']:
            return TextInput(multiline=False, input_filter='int')
           
        return TextInput(multiline=False)

    def salvar_dados(self):
        dados = {}
        for nome, w in self.input_widgets.items():
            if isinstance(w, TextInput):
                dados[nome] = w.text.strip() or None
            elif isinstance(w, Switch):
                dados[nome] = 'S' if w.active else 'N'
            elif isinstance(w, Spinner):
                dados[nome] = w.convenios_map.get(w.text) if w.text != 'Selecione' else None
       
        # Validação simples
        if any(v is None for k, v in dados.items() if 'id_' in k):
            self.show_popup("Atenção", "Por favor, selecione todas as opções obrigatórias.")
            return
        colunas = ', '.join(dados.keys())
        placeholders = ', '.join(['%s'] * len(dados))
        sql = f"INSERT INTO {self.table_name} ({colunas}) VALUES ({placeholders})"
       
        conn = conectar_db()
        cursor = conn.cursor()
        try:
            cursor.execute(sql, list(dados.values()))
            conn.commit()
            self.show_popup("Sucesso!", "Dados salvos.")
            # Limpar formulário após salvar
            for widget in self.input_widgets.values():
                if isinstance(widget, TextInput):
                    widget.text = ""
                elif isinstance(widget, Spinner):
                    widget.text = "Selecione"
        except Exception as e:
            conn.rollback()
            self.show_popup("Erro", f"Falha ao salvar: {e}")
        finally:
            cursor.close()
            conn.close()

    def show_popup(self, title, message):
        App.get_running_app().show_popup(title, message)

class AppointmentScreen(Screen):
    def on_enter(self, *args):
        self.carregar_dados_dos_spinners()
        self.ids.data_input.text = ''
        self.ids.hora_input.text = ''
        self.ids.duracao_label.text = ''
        # Resetar spinners para o valor padrão
        self.ids.paciente_spinner.text = 'Selecione o Paciente'
        self.ids.dentista_spinner.text = 'Selecione o Dentista'
        self.ids.procedimento_spinner.text = 'Selecione o Procedimento'

    def carregar_dados_dos_spinners(self):
        conn = conectar_db()
        if not conn:
            return
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT id, nome, cpf FROM pacientes WHERE vigente = 'S' ORDER BY nome")
            pacientes_db = cursor.fetchall()
            pacientes_map = {f"{row['nome']} (CPF: {row['cpf'] or 'N/A'})": row['id'] for row in pacientes_db}
            self.ids.paciente_spinner.values = list(pacientes_map.keys())
            self.ids.paciente_spinner.pacientes_map = pacientes_map

            cursor.execute("SELECT id, nome FROM medicos WHERE vigente = 'S' ORDER BY nome")
            dentistas = {row['nome']: row['id'] for row in cursor.fetchall()}
            self.ids.dentista_spinner.values = list(dentistas.keys())
            self.ids.dentista_spinner.dentistas_map = dentistas

            cursor.execute("SELECT id, nome, duracao FROM procedimentos WHERE vigente = 'S' ORDER BY nome")
            procedimentos_db = cursor.fetchall()
            procedimentos_map = {row['nome']: {'id': row['id'], 'duracao': row['duracao']} for row in procedimentos_db}
            self.ids.procedimento_spinner.values = list(procedimentos_map.keys())
            self.ids.procedimento_spinner.procedimentos_map = procedimentos_map
        except Exception as e:
            App.get_running_app().show_popup("Erro", f"Não foi possível carregar dados: {e}")
        finally:
            cursor.close()
            conn.close()

    def atualizar_duracao(self):
        nome_procedimento = self.ids.procedimento_spinner.text
        if nome_procedimento in self.ids.procedimento_spinner.procedimentos_map:
            duracao = self.ids.procedimento_spinner.procedimentos_map[nome_procedimento]['duracao']
            self.ids.duracao_label.text = f"({duracao} min)"
        else:
            # Se não há procedimento selecionado, mostra duração padrão
            self.ids.duracao_label.text = "(30 min padrão)"

    def salvar_agendamento(self):
        try:
            nome_paciente = self.ids.paciente_spinner.text
            nome_dentista = self.ids.dentista_spinner.text
            nome_procedimento = self.ids.procedimento_spinner.text
        
            # Tornar procedimento opcional
            if 'Selecione' in nome_paciente or 'Selecione' in nome_dentista:
                App.get_running_app().show_popup("Atenção", "Selecione paciente e dentista.")
                return
            
            id_paciente = self.ids.paciente_spinner.pacientes_map[nome_paciente]
            id_dentista = self.ids.dentista_spinner.dentistas_map[nome_dentista]
            
            # Procedimento é opcional - usar None se não selecionado
            if 'Selecione' in nome_procedimento:
                id_procedimento = None
                duracao_consulta = 30  # Duração padrão de 30 minutos se não houver procedimento
            else:
                procedimento_info = self.ids.procedimento_spinner.procedimentos_map[nome_procedimento]
                id_procedimento = procedimento_info['id']
                duracao_consulta = procedimento_info['duracao']
            
            data_str = self.ids.data_input.text
            hora_str = self.ids.hora_input.text
        
            data_ini = datetime.datetime.strptime(f"{data_str} {hora_str}", "%Y-%m-%d %H:%M")
            data_fim = data_ini + datetime.timedelta(minutes=duracao_consulta)
        except (ValueError, KeyError):
            App.get_running_app().show_popup("Atenção", "Preencha a data e hora no formato correto (AAAA-MM-DD e HH:MM).")
            return
        
        conn = conectar_db()
        cursor = conn.cursor(dictionary=True)
        try:
            # Verifica conflito de horário para o mesmo médico
            cursor.execute(
                "SELECT id FROM consultas WHERE id_medico = %s AND (%s < data_fim AND data_ini < %s)",
                (id_dentista, data_ini, data_fim)
            )
            if cursor.fetchone():
                App.get_running_app().show_popup("Conflito", "Já existe uma consulta para este dentista no horário selecionado.")
                return
            
            # Insere a nova consulta
            sql = "INSERT INTO consultas (id_paciente, id_medico, id_procedimento, data_ini, data_fim, id_situacao) VALUES (%s, %s, %s, %s, %s, %s)"
            # id_situacao=1 pode significar 'Agendada'
            valores = (id_paciente, id_dentista, id_procedimento, data_ini, data_fim, 1)
        
            cursor.execute(sql, valores)
            conn.commit()
            
            # Mensagem personalizada baseada se tem procedimento ou não
            if id_procedimento:
                mensagem = "Consulta agendada com procedimento."
            else:
                mensagem = "Consulta agendada (sem procedimento específico)."
                
            App.get_running_app().show_popup("Sucesso!", mensagem)
            self.on_enter() # Limpa a tela para novo agendamento
        except Exception as e:
            conn.rollback()
            App.get_running_app().show_popup("Erro", f"Falha ao agendar: {e}")
        finally:
            cursor.close()
            conn.close()

class DoctorScheduleScreen(Screen):
    dias_semana_map = {'Domingo': 1, 'Segunda-feira': 2, 'Terça-feira': 3, 'Quarta-feira': 4, 'Quinta-feira': 5, 'Sexta-feira': 6, 'Sábado': 7}
    dias_semana_inv_map = {v: k for k, v in dias_semana_map.items()}

    def on_enter(self, *args):
        self.carregar_dentistas()
        self.limpar_campos()
        self.ids.agenda_display_grid.clear_widgets()

    def carregar_dentistas(self):
        conn = conectar_db()
        if not conn: return
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT id, nome FROM medicos WHERE vigente = 'S' ORDER BY nome")
            self.medicos_map = {row['nome']: row['id'] for row in cursor.fetchall()}
            self.ids.medico_agenda_spinner.values = list(self.medicos_map.keys())
        except Exception as e:
            App.get_running_app().show_popup("Erro", f"Não foi possível carregar dentistas: {e}")
        finally:
            cursor.close()
            conn.close()

    def exibir_agenda_medico(self):
        nome_medico = self.ids.medico_agenda_spinner.text
        if 'Selecione' in nome_medico:
            self.ids.agenda_display_grid.clear_widgets()
            return
       
        id_medico = self.medicos_map[nome_medico]
        conn = conectar_db()
        if not conn: return
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM agenda_medica WHERE id_medico = %s", (id_medico,))
            agenda_data = {row['dia_semana']: row for row in cursor.fetchall()}
           
            grid = self.ids.agenda_display_grid
            grid.clear_widgets()
            # Adiciona cabeçalhos
            for header in ['Dia', 'Início Manhã', 'Fim Manhã', 'Início Tarde', 'Fim Tarde']:
                grid.add_widget(Label(text=header, bold=True))
            # Popula a grade com os horários
            for dia_num in range(1, 8):
                dia_str = self.dias_semana_inv_map[dia_num]
                grid.add_widget(Label(text=dia_str))
                if dia_num in agenda_data:
                    item = agenda_data[dia_num]
                    grid.add_widget(Label(text=str(item['hora_ini_mat']) if item['hora_ini_mat'] else '-'))
                    grid.add_widget(Label(text=str(item['hora_fim_mat']) if item['hora_fim_mat'] else '-'))
                    grid.add_widget(Label(text=str(item['hora_ini_vesp']) if item['hora_ini_vesp'] else '-'))
                    grid.add_widget(Label(text=str(item['hora_fim_vesp']) if item['hora_fim_vesp'] else '-'))
                else:
                    for _ in range(4):
                        grid.add_widget(Label(text='Não definido'))
        except Exception as e:
            App.get_running_app().show_popup("Erro", f"Não foi possível exibir a agenda: {e}")
        finally:
            cursor.close()
            conn.close()

    def salvar_agenda(self):
        nome_medico = self.ids.medico_agenda_spinner.text
        dia_semana_str = self.ids.dia_semana_spinner.text
        if 'Selecione' in nome_medico or 'Selecione' in dia_semana_str:
            App.get_running_app().show_popup("Atenção", "Selecione um dentista e um dia da semana.")
            return
        id_medico = self.medicos_map[nome_medico]
        dia_semana_num = self.dias_semana_map[dia_semana_str]
        # Pega e valida os horários, convertendo campos vazios para None
        horarios = {
            'hora_ini_mat': self.ids.inicio_manha_input.text or None,
            'hora_fim_mat': self.ids.fim_manha_input.text or None,
            'hora_ini_vesp': self.ids.inicio_tarde_input.text or None,
            'hora_fim_vesp': self.ids.fim_tarde_input.text or None,
        }
       
        try:
            for k, v in horarios.items():
                if v:
                    datetime.datetime.strptime(v, '%H:%M')
        except ValueError:
            App.get_running_app().show_popup("Erro de Formato", "Use o formato HH:MM para os horários.")
            return
        conn = conectar_db()
        if not conn: return
        cursor = conn.cursor()
        try:
            # Verifica se já existe um registro para o dia para decidir entre INSERT e UPDATE
            cursor.execute("SELECT id FROM agenda_medica WHERE id_medico = %s AND dia_semana = %s", (id_medico, dia_semana_num))
           
            if cursor.fetchone():
                # UPDATE
                sql = """
                    UPDATE agenda_medica SET
                    hora_ini_mat = %s, hora_fim_mat = %s,
                    hora_ini_vesp = %s, hora_fim_vesp = %s
                    WHERE id_medico = %s AND dia_semana = %s
                """
                valores = (*horarios.values(), id_medico, dia_semana_num)
            else:
                # INSERT
                sql = """
                    INSERT INTO agenda_medica
                    (id_medico, dia_semana, hora_ini_mat, hora_fim_mat, hora_ini_vesp, hora_fim_vesp)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """
                valores = (id_medico, dia_semana_num, *horarios.values())
            cursor.execute(sql, valores)
            conn.commit()
            App.get_running_app().show_popup("Sucesso", "Agenda salva com sucesso!")
            self.exibir_agenda_medico() # Atualiza a visualização
            self.limpar_campos()
        except Exception as e:
            conn.rollback()
            App.get_running_app().show_popup("Erro", f"Não foi possível salvar a agenda: {e}")
        finally:
            cursor.close()
            conn.close()

    def limpar_campos(self):
        self.ids.dia_semana_spinner.text = 'Selecione...'
        self.ids.inicio_manha_input.text = ''
        self.ids.fim_manha_input.text = ''
        self.ids.inicio_tarde_input.text = ''
        self.ids.fim_tarde_input.text = ''

class ConsultorioApp(App):
    def build(self):
        # Carrega o arquivo KV apenas uma vez - método mais seguro
        try:
            # Tente carregar de diferentes locais
            if Builder.load_file('app/consultorio.kv'):
                print("KV carregado de app/consultorio.kv")
            elif Builder.load_file('consultorio.kv'):
                print("KV carregado de consultorio.kv")
            else:
                # Se não encontrar, use load_string como fallback
                print("Usando fallback para carregamento KV")
        except Exception as e:
            print(f"Erro ao carregar KV: {e}")
        
        sm = ScreenManager()
        sm.add_widget(MenuScreen(name='menu'))
        sm.add_widget(GenericFormScreen(name='generic_form'))
        sm.add_widget(AppointmentScreen(name='appointment_screen'))
        sm.add_widget(DoctorScheduleScreen(name='doctor_schedule_screen'))
        
        sm.current = 'menu'
        return sm

    def on_start(self):
        pass

    def show_popup(self, title, message):
        """Cria popup programaticamente para evitar problemas com KV"""
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        content.add_widget(Label(text=message, size_hint_y=0.7))
        btn = Button(text='OK', size_hint_y=0.3)
        
        popup = Popup(title=title, content=content, 
                     size_hint=(0.6, 0.4), auto_dismiss=False)
        
        btn.bind(on_press=popup.dismiss)
        content.add_widget(btn)
        popup.open()

if __name__ == '__main__':
    ConsultorioApp().run()