###- Imports
import customtkinter as ctk
from customtkinter import CTkFont
from CTkScrollableDropdownPP import CTkScrollableDropdown
import MainBotManager as BotMain
###-

###- Constants
# Colours (start with Col_ for easier coding access)
Col_Main_Background = '#0B0F19'
Col_Panels_Base = '#0F1623'
Col_Panels_Elevated = '#1C2638'
Col_Borders = '#283449'
Col_Title_Background = '#3456A4'
Col_Header_Background = '#202C40'

Col_Button = '#283449'
Col_Button_Hover = '#35445D'

Col_Primary_Text = '#F1F5F9'
Col_Secondary_Text = '#A0AEC0'
Col_Muted_Text = '#8492A6'
Col_Disabled_Text = '#536174'

Col_Buy_Button = '#0B6623'
Col_Buy_Button_Hover = '#15963A'
Col_Sell_Button = '#C9364B'
Col_Sell_Button_Hover = '#E5485E'
Col_Run_Button = '#087F91'
Col_Run_Button_Hover = '#099DB0'


###- Functions

def only_numbers(new_value):
    # Allow clearing the box or starting with a decimal point (e.g., ".5")
    if new_value in ("", "."):
        return True
    try:
        float(new_value)
        return True
    except ValueError:
        return False

###-

###- Classes
class ScrollableLabelButtonFrameHorizontal(ctk.CTkScrollableFrame):
    def __init__(self, master, command=None, **kwargs):
        super().__init__(master, **kwargs)
        self.grid_columnconfigure(0, weight=1)

        self.command = command
        self.radiobutton_variable = ctk.StringVar()
        self.button_list = []

        self.configure(fg_color=Col_Panels_Base)

    def add_item(self, item, image=None):
        def on_click():
            self.radiobutton_variable.set(item)
            if self.command is not None:
                self.command()

        button = ctk.CTkButton(self, text=item, width=100, height=24, command=on_click, hover_color=Col_Button_Hover, fg_color=Col_Button)
        button.grid(row=0, column=len(self.button_list), padx=(0, 10), pady=5)
        self.button_list.append(button)

    def get_selected_item(self):
        return self.radiobutton_variable.get()

    def remove_item(self, item):
        for button in self.button_list:
            if item == button.cget("text"):
                button.destroy()
                self.button_list.remove(button)
                return

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("800x500")
        self.title("Stock Bot Project")
        self.vcmd = (self.register(only_numbers), "%P")

        self.Selected_Model = BotMain.models[0].__name__.split('.')[-1]
        self.Selected_Ticker = 'MMM'
        self.Selected_Quantity = 0

        self.Selected_Action = 'Run_Program'

        self.PULL_DATA = True
        self.PREDICT = True
        self.SAVE_DICTS = True
        self.LOAD_DICTS = False # When running normally, only one that should be false
        self.SELL = True
        self.BUY = True
        self.RANK_MODELS = True

        self.PROGRAM_RUNNING = 0

        # Declare dicts (populated at the load of their pages for up-to-date information)
        self.Dict_Current_Positions = {}
        self.Dict_Stock_Prices = {}
        self.Dict_Ranked_Models = {}

        self.Page_Bot_Info()

    def Page_Bot_Info(self):
        for item in self.winfo_children():
            item.destroy()

        # Refresh the rankings and the positions
        # (this will slow down reload times significantly but must be done for up to date info)
        self.Dict_Ranked_Models = BotMain.Manager.RankModels(BotMain.models)

        for model in BotMain.models:
            model_name = model.__name__.split('.')[-1]
            trading_client = BotMain.Manager.alpaca_helper.GetTradingClient(getattr(BotMain.configML, f'CONST_ALPACA_KEY_{model_name}'), getattr(BotMain.configML, f'CONST_ALPACA_SECRET_{model_name}'))
            self.Dict_Current_Positions[model_name] = BotMain.Manager.alpaca_helper.GetCurrentPositions(trading_client)

        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=0)
        self.grid_columnconfigure(tuple(range(2)), weight=1, uniform="equal_col")

        # Title Block
        title_height = int(self.winfo_screenheight() / 10)
        self.frame_title = ctk.CTkFrame(master=self,
                           fg_color=Col_Panels_Base,
                           border_width=3,
                           border_color=Col_Borders,
                           height=title_height)
        self.frame_title.grid(row=0, column=0, padx=0, pady=0, sticky="new", columnspan=2)

        self.frame_title.grid_propagate(False)
        self.frame_title.grid_rowconfigure(0, weight=1)
        self.frame_title.grid_columnconfigure(0, weight=1)
        self.frame_title.grid_columnconfigure(1, weight=1)
        self.frame_title.grid_columnconfigure(2, weight=1)

        self.label_title = ctk.CTkLabel(master=self.frame_title,
                             text="Stock Bot Project",
                             text_color="white",
                             fg_color=Col_Title_Background,
                             corner_radius=6,
                             border_color=Col_Borders,
                             border_width=3,
                             height=39,
                             font=("Arial", 22))
        self.label_title.grid(row=0, column=0, padx=6, pady=0, sticky="ew", columnspan=2)

        self.button_actions = ctk.CTkButton(master=self.frame_title,
                                            command= lambda: self.Page_Bot_Actions(),
                                            text='Bot Actions ⟶',
                                            fg_color=Col_Button,
                                            hover_color=Col_Button_Hover,
                                            text_color='white',
                                            height=39,
                                            font=('Arial', 22))
        self.button_actions.grid(row=0, column=2, padx=6, pady=0, sticky="ew")


        # Total Information Block
        self.frame_total_info = ctk.CTkFrame(master=self,
                                            fg_color=Col_Panels_Base,
                                            border_width=3,
                                            border_color=Col_Borders)
        self.frame_total_info.grid(row=1, column=0, padx=6, pady=3, sticky="nsew")

        self.frame_total_info.grid_rowconfigure(0, weight=0)
        self.frame_total_info.grid_rowconfigure(1, weight=1)

        self.frame_total_info.grid_columnconfigure(0, weight=1)
        self.frame_total_info.grid_propagate(False)


        self.label_title_total_info = ctk.CTkLabel(master=self.frame_total_info,
                                        text="Stock Bot Project Info",
                                        text_color="White",
                                        fg_color=Col_Header_Background,
                                        corner_radius=6,
                                        font=("Arial", 18),
                                        border_width=3,
                                        border_color=Col_Borders)
        self.label_title_total_info.grid(row=0, column=0, padx=6, pady=(9,6), sticky="nsew")

        self.frame_total_info_table = ctk.CTkFrame(master=self.frame_total_info,
                                             fg_color=Col_Panels_Elevated,
                                             border_width=3,
                                             border_color=Col_Borders)
        self.frame_total_info_table.grid(row=1, column=0, padx=6, pady=3, sticky="nsew")
        self.frame_total_info_table.grid_columnconfigure(0, weight=1)
        self.frame_total_info_table.grid_columnconfigure(1, weight=1)

        self.frame_total_info_table.grid_rowconfigure(0, weight=1)

        self.textbox_total_info_title = ctk.CTkTextbox(master=self.frame_total_info_table,
                                 fg_color="transparent",
                                 text_color="white",
                                 activate_scrollbars=False,
                                 font=("Arial", 15),
                                 wrap='none')

        self.textbox_total_info_value = ctk.CTkTextbox(master=self.frame_total_info_table,
                                                       fg_color="transparent",
                                                       text_color="white",
                                                       activate_scrollbars=False,
                                                       font=("Arial", 15),
                                                       wrap='none')

        # Add the rankings to a textbox
        Bot_Ranking = []
        Dict_Ranked_Models_Temp = self.Dict_Ranked_Models.copy()
        for i in range(len(Dict_Ranked_Models_Temp)):
            highest_value = 0
            highest_value_name = ''
            for model, metrics in Dict_Ranked_Models_Temp.items():
                if metrics['Total_Equity'] > highest_value:
                    highest_value = metrics['Total_Equity']
                    highest_value_name = model
            Bot_Ranking.append([highest_value_name, highest_value])
            Dict_Ranked_Models_Temp.pop(highest_value_name)

        for i in range(len(Bot_Ranking)):
            self.textbox_total_info_title.insert(f"{i + 1}.0", f'#{i + 1}. {Bot_Ranking[i][0]}\n')
            self.textbox_total_info_value.insert(f"{i + 1}.0", f'{' '*22}${Bot_Ranking[i][1]}\n')

        self.textbox_total_info_title.grid(row=0, column=0, padx=6, pady=3, sticky="nsew")
        self.textbox_total_info_value.grid(row=0, column=1, padx=6, pady=3, sticky="nsew")

        self.textbox_total_info_title.configure(state='disabled')
        self.textbox_total_info_value.configure(state='disabled')

        # Selected Bot Info Block
        def Block_Selected_Bot_Info(self):
            self.frame_bot_info = ctk.CTkFrame(master=self, fg_color=Col_Panels_Base, border_width=3, border_color=Col_Borders)
            self.frame_bot_info.grid(row=1, column=1, padx=3, pady=3, sticky="nsew")

            self.frame_bot_info.grid_rowconfigure(0, weight=0)
            self.frame_bot_info.grid_rowconfigure(1, weight=1)

            self.frame_bot_info.grid_columnconfigure(0, weight=1)
            self.frame_bot_info.grid_propagate(False)


            #title_selected_height = int(self.winfo_screenheight() / 12)
            self.label_title_selected_model_info = ctk.CTkLabel(master=self.frame_bot_info,
                                                       #height=title_selected_height,
                                                       text=f"Statistics for Bot {self.Selected_Model}",
                                                       text_color="White",
                                                       fg_color=Col_Header_Background,
                                                       corner_radius=6,
                                                       font=("Arial", 18),
                                                       border_width=3,
                                                       border_color=Col_Borders)
            self.label_title_selected_model_info.grid(row=0, column=0, padx=6, pady=(9,6), sticky="nsew")

            self.frame_bot_info_columns = ctk.CTkFrame(master=self.frame_bot_info, fg_color=Col_Panels_Elevated, border_width=3, border_color=Col_Borders)
            self.frame_bot_info_columns.grid(row=1, column=0, padx=6, pady=3, sticky="nsew")

            # Table Headers
            gapsize = 9
            headers_height = int(self.winfo_screenheight() / 16)
            self.textbox_selected_model_info_title = ctk.CTkTextbox(master=self.frame_bot_info_columns, height=headers_height, activate_scrollbars=False, fg_color="transparent", text_color="white", font=("Arial", 12), wrap='none')

            self.textbox_selected_model_info_title.insert("1.0",f'Number{' '*gapsize}Ticker{' '*(gapsize+3)}Entry($){' '*(gapsize-3)}Current Price($){' '*(gapsize-6)}Quantity\n')
            self.textbox_selected_model_info_title.insert("2.0", "-" * 100)

            self.textbox_selected_model_info_title.grid(row=0, column=0, padx=6, pady=(3,0), sticky="nsew", columnspan=5)
            self.textbox_selected_model_info_title.configure(state='disabled')

            # Columns with Column Frame
            self.frame_bot_info_columns.grid_rowconfigure(0, weight=0)
            self.frame_bot_info_columns.grid_rowconfigure(1, weight=1)


            self.frame_bot_info_columns.grid_columnconfigure(0, weight=1)
            self.frame_bot_info_columns.grid_columnconfigure(1, weight=1)
            self.frame_bot_info_columns.grid_columnconfigure(2, weight=1)
            self.frame_bot_info_columns.grid_columnconfigure(3, weight=1)
            self.frame_bot_info_columns.grid_columnconfigure(4, weight=1)

            column_width = self.frame_bot_info_columns.cget('width') / 5
            self.textbox_selected_model_info_number   = ctk.CTkTextbox(master = self.frame_bot_info_columns, width = column_width, activate_scrollbars=False, fg_color = "transparent", text_color = "white", font = ("Arial", 12), wrap = 'none')
            self.textbox_selected_model_info_ticker   = ctk.CTkTextbox(master = self.frame_bot_info_columns, width = column_width, activate_scrollbars=False, fg_color = "transparent", text_color = "white", font = ("Arial", 12), wrap = 'none')
            self.textbox_selected_model_info_entry    = ctk.CTkTextbox(master = self.frame_bot_info_columns, width = column_width, activate_scrollbars=False, fg_color = "transparent", text_color = "white", font = ("Arial", 12), wrap = 'none')
            self.textbox_selected_model_info_price    = ctk.CTkTextbox(master = self.frame_bot_info_columns, width = column_width, activate_scrollbars=False, fg_color = "transparent", text_color = "white", font = ("Arial", 12), wrap = 'none')
            self.textbox_selected_model_info_quantity = ctk.CTkTextbox(master = self.frame_bot_info_columns, width = column_width, activate_scrollbars=False, fg_color = "transparent", text_color = "white", font = ("Arial", 12), wrap = 'none')

            # Add the rankings to a textbox
            items_text = []
            for position, metrics in self.Dict_Current_Positions[self.Selected_Model].items():
                items_text.append((str(list(self.Dict_Current_Positions[self.Selected_Model]).index(position) + 1),str(position),str(metrics['Average_Entry_Price']),str(metrics['Current_Price']),str(metrics['Quantity'])))

            for i in range(len(items_text)):
                #self.textbox_selected_model_info.insert(f"{list(self.Dict_Current_Positions[self.Selected_Model]).index(position) + 3}.0", f'     {list(self.Dict_Current_Positions[self.Selected_Model]).index(position) + 1:<{number_width}}{position:<{ticker_width}}{metrics['Average_Entry_Price']:<{entry_width}}{metrics['Current_Price']:<{price_width}}{metrics['Quantity']}\n')
                self.textbox_selected_model_info_number.insert(   f"{i + 3}.0", f'   {items_text[i][0]}\n')
                self.textbox_selected_model_info_ticker.insert(   f"{i + 3}.0", f'{items_text[i][1]}\n')
                self.textbox_selected_model_info_entry.insert(    f"{i + 3}.0", f'{items_text[i][2]}\n')
                self.textbox_selected_model_info_price.insert(    f"{i + 3}.0", f'{items_text[i][3]}\n')
                self.textbox_selected_model_info_quantity.insert( f"{i + 3}.0", f'{items_text[i][4]}\n')



            #self.textbox_selected_model_info.bind("<Configure>", self.fit_single_line)

            self.textbox_selected_model_info_number.grid  (row=1, column=0, padx=(6,0), pady=(0,3), sticky="nsew")
            self.textbox_selected_model_info_ticker.grid  (row=1, column=1, padx=0, pady=(0,3), sticky="nsew")
            self.textbox_selected_model_info_entry.grid   (row=1, column=2, padx=0, pady=(0,3), sticky="nsew")
            self.textbox_selected_model_info_price.grid   (row=1, column=3, padx=0, pady=(0,3), sticky="nsew")
            self.textbox_selected_model_info_quantity.grid(row=1, column=4, padx=(0,6), pady=(0,3), sticky="nsew")


            self.textbox_selected_model_info_number.configure  (state='disabled')
            self.textbox_selected_model_info_ticker.configure  (state='disabled')
            self.textbox_selected_model_info_entry.configure   (state='disabled')
            self.textbox_selected_model_info_price.configure   (state='disabled')
            self.textbox_selected_model_info_quantity.configure(state='disabled')


        # Call Block_Selected_Bot_Info
        Block_Selected_Bot_Info(self)

        # Horizontal Bots List Carousel
        horizontal_bots_list_height = int(self.winfo_screenheight() / 6)
        self.frame_bots_list = ctk.CTkFrame(master=self,
                                        fg_color=Col_Panels_Base,
                                        border_width=3,
                                        border_color=Col_Borders,
                                        height=horizontal_bots_list_height)
        self.frame_bots_list.grid(row=2, column=0, padx=0, pady=0, sticky="sew", columnspan=2)

        self.frame_bots_list.grid_propagate(False)
        self.frame_bots_list.grid_rowconfigure(0, weight=1)
        self.frame_bots_list.grid_columnconfigure(0, weight=1)

        self.horizontal_bots_list = ScrollableLabelButtonFrameHorizontal(master=self.frame_bots_list,
                                                               command=lambda: (setattr(self, 'Selected_Model', self.horizontal_bots_list.get_selected_item()), Block_Selected_Bot_Info(self)),
                                                               label_text="List of Current Bot Models",
                                                               label_fg_color=Col_Panels_Elevated,
                                                               orientation='horizontal'
                                                               )

        # Add the models to the buttons list
        for model in BotMain.models:
            model_name = model.__name__
            model_name = model_name.split('.')[-1]
            self.horizontal_bots_list.add_item(model_name)
        self.horizontal_bots_list.grid(row=0, column=0, padx=6, pady=6, sticky='nsew')

    def Page_Bot_Actions(self):
        for item in self.winfo_children():
            item.destroy()

        # Refresh the rankings and the positions
        # (this will slow down reload times significantly but must be done for up to date info)
        historical_data_client = BotMain.Manager.alpaca_helper.GetHistoricalDataClient(BotMain.configML.CONST_ALPACA_KEY_MAIN, BotMain.configML.CONST_ALPACA_SECRET_MAIN)
        self.Dict_Stock_Prices = BotMain.Manager.alpaca_helper.Get_Current_Prices(historical_data_client, BotMain.configML.CONST_STOCK_SYMBOLS)


        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=0)
        self.grid_columnconfigure(tuple(range(2)), weight=1, uniform="equal_col")

        # Title Block
        title_height = int(self.winfo_screenheight() / 12)
        self.frame_title = ctk.CTkFrame(master=self,
                                        fg_color=Col_Panels_Base,
                                        border_width=3,
                                        border_color=Col_Borders,
                                        height=title_height)
        self.frame_title.grid(row=0, column=0, padx=0, pady=0, sticky="new", columnspan=2)

        self.frame_title.grid_propagate(False)
        self.frame_title.grid_rowconfigure(0, weight=1)
        self.frame_title.grid_columnconfigure(0, weight=1)

        self.label_title = ctk.CTkLabel(master=self.frame_title,
                                        text="Bot Actions Menu",
                                        text_color="white",
                                        fg_color=Col_Title_Background,
                                        border_width=3,
                                        border_color=Col_Borders,
                                        corner_radius=6,
                                        height=39,
                                        font=("Arial", 22))
        self.label_title.grid(row=0, column=0, padx=9, pady=9, sticky="ew")

        # Total Information Block
        self.frame_action_buttons = ctk.CTkFrame(master=self,
                                            fg_color=Col_Panels_Base,
                                            border_width=3,
                                            border_color=Col_Borders)
        self.frame_action_buttons.grid(row=1, column=0, padx=3, pady=3, sticky="nsew")

        self.frame_action_buttons.grid_rowconfigure(0, weight=1)
        self.frame_action_buttons.grid_rowconfigure(1, weight=1)
        self.frame_action_buttons.grid_rowconfigure(2, weight=1)
        self.frame_action_buttons.grid_rowconfigure(3, weight=1)

        self.frame_action_buttons.grid_columnconfigure(0, weight=1)
        self.frame_action_buttons.grid_columnconfigure(1, weight=1)

        def Bot_Action_Forms(self):
            self.frame_action_form = ctk.CTkFrame(master=self,
                                                  fg_color=Col_Panels_Base,
                                                  border_width=3,
                                                  border_color=Col_Borders)
            self.frame_action_form.grid(row=1, column=1, padx=3, pady=3, sticky="nsew")

            for item in self.frame_action_form.winfo_children():
                item.destroy()

            def on_enter(event=None):
                setattr(self, 'Selected_Quantity', self.entry_quantity.get())
                Bot_Action_Forms(self)

            self.label_title_selected_action = ctk.CTkLabel(master=self.frame_action_form,
                                                       text=f'{self.Selected_Action.replace('_', ' ')}',
                                                       text_color="White",
                                                       corner_radius=6,
                                                       fg_color=Col_Header_Background,
                                                       font=("Arial", 20),
                                                       border_width=3,
                                                       border_color=Col_Borders)
            self.label_title_selected_action.grid(row=0, column=0, padx=6, pady=(12,9), sticky="new", columnspan=3)

            # If statement for Run Program
            if self.Selected_Action == 'Run_Program':
                self.frame_action_form.grid_columnconfigure(0, weight=2)
                self.frame_action_form.grid_columnconfigure(1, weight=1)
                self.frame_action_form.grid_columnconfigure(2, weight=1)

                self.label_download_data = ctk.CTkLabel(master=self.frame_action_form,
                                                         text=f'Download stock data:',
                                                         text_color="White",
                                                         fg_color=Col_Panels_Elevated,
                                                         corner_radius=6,
                                                         font=("Arial", 12))
                self.label_download_data.grid(row=1, column=0, padx=6, pady=3, sticky="ew", columnspan=2)

                check_var_download_data = ctk.StringVar(value=('on' if self.PULL_DATA else 'off'))
                self.checkbox_download_data = ctk.CTkCheckBox(master=self.frame_action_form, command= lambda: setattr(self, 'PULL_DATA', True if check_var_download_data.get() == 'on' else False), variable=check_var_download_data, onvalue="on", offvalue="off", text='')
                self.checkbox_download_data.grid(row=1, column=2, padx=6, pady=3, sticky="ew")


                self.label_make_stock_predictions= ctk.CTkLabel(master=self.frame_action_form,
                                                           text=f'Make price predictions:',
                                                           text_color="White",
                                                           corner_radius=6,
                                                           fg_color=Col_Panels_Elevated,
                                                           font=("Arial", 12))
                self.label_make_stock_predictions.grid(row=2, column=0, padx=6, pady=3, sticky="ew", columnspan=2)

                check_var_make_stock_predictions = ctk.StringVar(value=('on' if self.PREDICT else 'off'))
                self.checkbox_make_stock_predictions = ctk.CTkCheckBox(master=self.frame_action_form, command= lambda: setattr(self, 'PREDICT', True if check_var_make_stock_predictions.get() == 'on' else False), variable=check_var_make_stock_predictions, onvalue="on", offvalue="off", text='')
                self.checkbox_make_stock_predictions.grid(row=2, column=2, padx=6, pady=3, sticky="ew")

                self.label_save_or_load= ctk.CTkLabel(master=self.frame_action_form,
                                                               text=f'Save or load predictions:',
                                                               text_color="White",
                                                               fg_color=Col_Panels_Elevated,
                                                               corner_radius=6,
                                                               font=("Arial", 12))
                self.label_save_or_load.grid(row=3, column=0, padx=6, pady=3, sticky="ew")


                self.radio_var = ctk.IntVar(value=(1 if self.SAVE_DICTS else 2))
                self.radiobutton_save_or_load_1 = ctk.CTkRadioButton(master=self.frame_action_form,
                                                        text="Save",
                                                        command= lambda: (setattr(self, 'SAVE_DICTS', True), setattr(self, 'LOAD_DICTS', False)),
                                                        variable=self.radio_var,
                                                        value=1)
                self.radiobutton_save_or_load_2 = ctk.CTkRadioButton(master=self.frame_action_form,
                                                       text="Load",
                                                       command= lambda: (setattr(self, 'SAVE_DICTS', False), setattr(self, 'LOAD_DICTS', True)),
                                                       variable=self.radio_var,
                                                       value=2)



                self.radiobutton_save_or_load_1.grid(row=3, column=1, padx=6, pady=3, sticky="ew")
                self.radiobutton_save_or_load_2.grid(row=3, column=2, padx=6, pady=3, sticky="ew")


                self.label_buy_stocks = ctk.CTkLabel(master=self.frame_action_form,
                                                                 text=f'Buy stocks:',
                                                                 text_color="White",
                                                                 fg_color=Col_Panels_Elevated,
                                                                 corner_radius=6,
                                                                 font=("Arial", 12))
                self.label_buy_stocks.grid(row=4, column=0, padx=6, pady=3, sticky="ew", columnspan=2)

                check_var_buy_stocks = ctk.StringVar(value=('on' if self.BUY else 'off'))
                self.checkbox_buy_stocks = ctk.CTkCheckBox(master=self.frame_action_form, command= lambda: setattr(self, 'BUY', True if check_var_buy_stocks.get() == 'on' else False), variable=check_var_buy_stocks, onvalue="on", offvalue="off", text='')
                self.checkbox_buy_stocks.grid(row=4, column=2, padx=6, pady=3, sticky="ew")

                self.label_sell_stocks = ctk.CTkLabel(master=self.frame_action_form,
                                                                 text=f'Sell stocks:',
                                                                 text_color="White",
                                                                 fg_color=Col_Panels_Elevated,
                                                                 corner_radius=6,
                                                                 font=("Arial", 12))
                self.label_sell_stocks.grid(row=5, column=0, padx=6, pady=3, sticky="ew", columnspan=2)

                check_var_sell_stocks = ctk.StringVar(value=('on' if self.SELL else 'off'))
                self.checkbox_sell_stocks = ctk.CTkCheckBox(master=self.frame_action_form, command= lambda: setattr(self, 'SELL', True if check_var_sell_stocks.get() == 'on' else False), variable=check_var_sell_stocks, onvalue="on", offvalue="off", text='')
                self.checkbox_sell_stocks.grid(row=5, column=2, padx=6, pady=3, sticky="ew")

                self.label_rank_models = ctk.CTkLabel(master=self.frame_action_form,
                                                      text=f'Rank models:',
                                                      text_color="White",
                                                      fg_color=Col_Panels_Elevated,
                                                      corner_radius=6,
                                                      font=("Arial", 12))
                self.label_rank_models.grid(row=6, column=0, padx=6, pady=3, sticky="ew", columnspan=2)

                check_var_rank_models = ctk.StringVar(value=('on' if self.RANK_MODELS else 'off'))
                self.checkbox_rank_models = ctk.CTkCheckBox(master=self.frame_action_form, command= lambda: setattr(self, 'RANK_MODELS', True if check_var_rank_models.get() == 'on' else False), variable=check_var_rank_models, onvalue="on", offvalue="off", text='')
                self.checkbox_rank_models.grid(row=6, column=2, padx=6, pady=3, sticky="ew")


                if self.PROGRAM_RUNNING == 0:
                    self.button_run_bot = ctk.CTkButton(master=self.frame_action_form,
                                                         text="Run Bot",
                                                         text_color="White",
                                                         fg_color=Col_Run_Button,
                                                         hover_color=Col_Run_Button_Hover,
                                                         corner_radius=6,
                                                         font=("Arial", 18),
                                                         command=lambda: (setattr(self, 'PROGRAM_RUNNING', 1), Bot_Action_Forms(self)))
                    self.button_run_bot.grid(row=7, column=0, padx=6, pady=6, sticky="ew", columnspan=3)
                elif self.PROGRAM_RUNNING == 1:
                    self.button_run_bot = ctk.CTkButton(master=self.frame_action_form,
                                                        text="Are you sure?",
                                                        text_color="White",
                                                        fg_color=Col_Run_Button,
                                                        hover_color=Col_Run_Button_Hover,
                                                        corner_radius=6,
                                                        font=("Arial", 18),
                                                        command=lambda: (setattr(self, 'PROGRAM_RUNNING', 2),
                                                                         Bot_Action_Forms(self)))
                    self.button_run_bot.grid(row=7, column=0, padx=6, pady=6, sticky="ew", columnspan=3)
                elif self.PROGRAM_RUNNING == 2:
                    self.label_bot_running = ctk.CTkLabel(master=self.frame_action_form,
                                                        text="Bot is Now Running...",
                                                        text_color="White",
                                                        fg_color=Col_Panels_Elevated,
                                                        corner_radius=6,
                                                        font=("Arial", 18))
                    BotMain.Run_Bot_Manager(self.PULL_DATA, self.PREDICT, self.SAVE_DICTS, self.LOAD_DICTS, self.SELL, self.BUY, self.RANK_MODELS)
                    self.label_bot_running.grid(row=7, column=0, padx=6, pady=6, sticky="ew", columnspan=3)
                    self.PROGRAM_RUNNING = 0
                    print(f'Bots have been successfully run!')
                    self.Page_Bot_Info()

            # If statement for Buying Stocks:
            if self.Selected_Action == 'Buy_Stock':
                if float(self.Selected_Quantity) > self.Dict_Ranked_Models[self.Selected_Model]['Total_Cash']:
                    self.Selected_Quantity = self.Dict_Ranked_Models[self.Selected_Model]['Total_Cash']

                self.frame_action_form.grid_columnconfigure(0, weight=1)
                self.frame_action_form.grid_columnconfigure(1, weight=1)

                self.label_title_selected_model = ctk.CTkLabel(master=self.frame_action_form,
                                                           text=f'{self.Selected_Model}',
                                                           text_color="White",
                                                           fg_color=Col_Panels_Elevated,
                                                           corner_radius=6,
                                                           font=("Arial", 12))
                self.label_title_selected_model.grid(row=1, column=0, padx=6, pady=3, sticky="ew")

                self.label_title_selected_model_cash = ctk.CTkLabel(master=self.frame_action_form,
                                                              text=f'Available to Spend: ${self.Dict_Ranked_Models[self.Selected_Model]['Total_Cash']}',
                                                              text_color="White",
                                                              fg_color=Col_Panels_Elevated,
                                                              corner_radius=6,
                                                              font=("Arial", 12))
                self.label_title_selected_model_cash.grid(row=1, column=1, padx=6, pady=3, sticky="ew")

                self.label_selected_stock = ctk.CTkLabel(master=self.frame_action_form,
                                                               text=f'Choose a ticker to buy:',
                                                               text_color="White",
                                                               fg_color=Col_Panels_Elevated,
                                                               corner_radius=6,
                                                               font=("Arial", 12))
                self.label_selected_stock.grid(row=2, column=0, padx=6, pady=3, sticky="ew")

                self.combobox_ticker = ctk.CTkComboBox(master=self.frame_action_form,
                                                       values=BotMain.configML.CONST_STOCK_SYMBOLS)
                self.combobox_ticker.set(self.Selected_Ticker)
                self.combobox_ticker.grid(row=2, column=1, padx=6, pady=3, sticky="ew")

                self.changed_value = False
                self.dropdown_ticker = CTkScrollableDropdown(attach=self.combobox_ticker,
                                                 values=BotMain.configML.CONST_STOCK_SYMBOLS,
                                                             command=lambda value: (setattr(self, 'changed_value', True) if self.Selected_Ticker != value else None, setattr(self, 'Selected_Ticker', value), self.combobox_ticker.set(value), Bot_Action_Forms(self) if self.changed_value else None),
                                                 hover_color="#3a3a3a",
                                                 font=("Arial", 12))

                self.label_title_total_cash = ctk.CTkLabel(master=self.frame_action_form,
                                                                  text=f'Enter dollar amount to spend',
                                                                  text_color="White",
                                                                  fg_color=Col_Panels_Elevated,
                                                                  corner_radius=6,
                                                                  font=("Arial", 12))
                self.label_title_total_cash.grid(row=3, column=0, padx=6, pady=3, sticky="ew")

                self.entry_quantity = ctk.CTkEntry(master=self.frame_action_form,
                                                   validate="key",
                                                   validatecommand=self.vcmd)
                self.entry_quantity.set(str(self.Selected_Quantity))
                self.entry_quantity.grid(row=3, column=1, padx=6, pady=3, sticky="ew")

                self.entry_quantity.bind("<Return>", on_enter)

                # Set the number of shares if the Selected_Quantity is not 0
                self.label_selected_ticker_cost = ctk.CTkLabel(master=self.frame_action_form,
                                                                  text=f'Cost per share: ${self.Dict_Stock_Prices[self.Selected_Ticker]:.2f}',
                                                                  text_color="White",
                                                                  fg_color=Col_Panels_Elevated,
                                                                  corner_radius=6,
                                                                  font=("Arial", 12))
                self.label_selected_ticker_cost.grid(row=4, column=0, padx=6, pady=3, sticky="ew")

                number_of_shares = round(float(self.Selected_Quantity) / self.Dict_Stock_Prices[self.Selected_Ticker], 2) if self.Selected_Quantity != 0 else 0
                self.label_selected_quantity = ctk.CTkLabel(master=self.frame_action_form,
                                                               text=f'Number of shares to buy: {number_of_shares}',
                                                               text_color="White",
                                                               fg_color=Col_Panels_Elevated,
                                                               corner_radius=6,
                                                               font=("Arial", 12))
                self.label_selected_quantity.grid(row=4, column=1, padx=6, pady=3, sticky="ew")

                if self.PROGRAM_RUNNING == 0:
                    if self.Selected_Model == 'Trad':
                        self.label_bot_running = ctk.CTkButton(master=self.frame_action_form,
                                                               text="Trad is not supported, change model...",
                                                               text_color="White",
                                                               fg_color=Col_Panels_Elevated,
                                                               font=("Arial", 18))
                        self.label_bot_running.grid(row=5, column=0, padx=6, pady=6, sticky="ew", columnspan=3)
                    else:
                        self.button_save_buy = ctk.CTkButton(master=self.frame_action_form,
                                                             text="Buy Stock",
                                                             text_color="White",
                                                             fg_color=Col_Buy_Button,
                                                             hover_color=Col_Buy_Button_Hover,
                                                             font=("Arial", 18),
                                                             command=lambda: (
                                                                 setattr(self, 'PROGRAM_RUNNING', 1),
                                                                 setattr(self, 'Selected_Quantity', self.entry_quantity.get()),
                                                                 setattr(self, 'Selected_Ticker', self.combobox_ticker.get()),
                                                                 Bot_Action_Forms(self)))
                        self.button_save_buy.grid(row=5, column=0, padx=6, pady=6, sticky="ew", columnspan=3)
                elif self.PROGRAM_RUNNING == 1:
                    self.button_save_buy = ctk.CTkButton(master=self.frame_action_form,
                                                         text="Are you sure?",
                                                         text_color="White",
                                                         fg_color=Col_Buy_Button,
                                                         hover_color=Col_Buy_Button_Hover,
                                                         font=("Arial", 18),
                                                         command=lambda: (
                                                             setattr(self, 'PROGRAM_RUNNING', 2),
                                                             setattr(self, 'Selected_Quantity',
                                                                     self.entry_quantity.get()),
                                                             setattr(self, 'Selected_Ticker',
                                                                     self.combobox_ticker.get()),
                                                             Bot_Action_Forms(self)))
                    self.button_save_buy.grid(row=5, column=0, padx=6, pady=6, sticky="ew", columnspan=3)
                elif self.PROGRAM_RUNNING == 2:
                    self.label_bot_running = ctk.CTkButton(master=self.frame_action_form,
                                                        text="Bot is Now Running...",
                                                        text_color="White",
                                                        fg_color=Col_Panels_Elevated,
                                                        font=("Arial", 18))
                    if self.Selected_Model == 'Trad':
                        print('Buying Trad Stock is not supported...')
                    else:
                        trading_client = BotMain.Manager.alpaca_helper.GetTradingClient(getattr(BotMain.configML, f'CONST_ALPACA_KEY_{self.Selected_Model}'), getattr(BotMain.configML, f'CONST_ALPACA_SECRET_{self.Selected_Model}'))
                        BotMain.Manager.alpaca_helper.BuyStock(trading_client, self.Selected_Ticker, number_of_shares)

                    self.label_bot_running.grid(row=5, column=0, padx=6, pady=6, sticky="ew", columnspan=3)
                    self.reset_form_variables()
                    print(f'{number_of_shares} Shares of {self.Selected_Ticker} have been successfully bought for model {self.Selected_Model}')
                    self.Page_Bot_Info()

            # If statement for Selling Stocks:
            if self.Selected_Action == 'Sell_Stock':
                # If the selected ticker is not owned by this bot, set the ticker to the first owned one
                if self.Selected_Ticker not in list(self.Dict_Current_Positions[self.Selected_Model].keys()):
                    self.Selected_Ticker = list(self.Dict_Current_Positions[self.Selected_Model].keys())[0]

                if float(self.Selected_Quantity) > float(self.Dict_Current_Positions[self.Selected_Model][self.Selected_Ticker]['Quantity']):
                    self.Selected_Quantity = self.Dict_Current_Positions[self.Selected_Model][self.Selected_Ticker]['Quantity']

                self.frame_action_form.grid_columnconfigure(0, weight=1)
                self.frame_action_form.grid_columnconfigure(1, weight=1)

                self.label_title_selected_model = ctk.CTkLabel(master=self.frame_action_form,
                                                               text=f'{self.Selected_Model}',
                                                               text_color="White",
                                                               fg_color=Col_Panels_Elevated,
                                                               corner_radius=6,
                                                               font=("Arial", 12))
                self.label_title_selected_model.grid(row=1, column=0, padx=6, pady=3, sticky="ew")

                self.label_selected_quantity = ctk.CTkLabel(master=self.frame_action_form,
                                                            text=f'Number of shares owned: {self.Dict_Current_Positions[self.Selected_Model][self.Selected_Ticker]['Quantity']}',
                                                            text_color="White",
                                                            fg_color=Col_Panels_Elevated,
                                                            corner_radius=6,
                                                            font=("Arial", 12))
                self.label_selected_quantity.grid(row=1, column=1, padx=6, pady=3, sticky="ew")

                self.label_selected_stock = ctk.CTkLabel(master=self.frame_action_form,
                                                         text=f'Choose a ticker to sell:',
                                                         text_color="White",
                                                         fg_color=Col_Panels_Elevated,
                                                         corner_radius=6,
                                                         font=("Arial", 12))
                self.label_selected_stock.grid(row=2, column=0, padx=6, pady=3, sticky="ew")

                self.combobox_ticker = ctk.CTkComboBox(master=self.frame_action_form,
                                                       values=list(self.Dict_Current_Positions[self.Selected_Model].keys()))
                self.combobox_ticker.set(self.Selected_Ticker)
                self.combobox_ticker.grid(row=2, column=1, padx=6, pady=3, sticky="ew")

                self.changed_value=False
                self.dropdown_ticker = CTkScrollableDropdown(attach=self.combobox_ticker,
                                                             values=list(self.Dict_Current_Positions[self.Selected_Model].keys()),
                                                             command=lambda value: (setattr(self, 'changed_value', True) if self.Selected_Ticker != value else None, setattr(self, 'Selected_Ticker', value), self.combobox_ticker.set(value), Bot_Action_Forms(self) if self.changed_value else None),
                                                             hover_color="#3a3a3a",
                                                             font=("Arial", 12))

                self.label_title_total_cash = ctk.CTkLabel(master=self.frame_action_form,
                                                           text=f'Enter quantity to sell',
                                                           text_color="White",
                                                           fg_color=Col_Panels_Elevated,
                                                           corner_radius=6,
                                                           font=("Arial", 12))
                self.label_title_total_cash.grid(row=3, column=0, padx=6, pady=3, sticky="ew")

                self.entry_quantity = ctk.CTkEntry(master=self.frame_action_form,
                                                   validate="key",
                                                   validatecommand=self.vcmd)
                self.entry_quantity.set(str(self.Selected_Quantity))
                self.entry_quantity.grid(row=3, column=1, padx=6, pady=3, sticky="ew")
                self.entry_quantity.bind('<Return>', on_enter)

                # Set the number of shares if the Selected_Quantity is not 0
                self.label_selected_ticker_cost = ctk.CTkLabel(master=self.frame_action_form,
                                                               text=f'Cost per share: ${self.Dict_Stock_Prices[self.Selected_Ticker]:.2f}',
                                                               text_color="White",
                                                               fg_color=Col_Panels_Elevated,
                                                               corner_radius=6,
                                                               font=("Arial", 12))
                self.label_selected_ticker_cost.grid(row=4, column=0, padx=6, pady=3, sticky="ew")

                number_of_dollars = round(float(self.Selected_Quantity) * self.Dict_Stock_Prices[self.Selected_Ticker], 2) if self.Selected_Quantity != 0 else 0
                self.label_selected_quantity = ctk.CTkLabel(master=self.frame_action_form,
                                                            text=f'Dollar amount to be sold: {number_of_dollars}',
                                                            text_color="White",
                                                            fg_color=Col_Panels_Elevated,
                                                            corner_radius=6,
                                                            font=("Arial", 12))
                self.label_selected_quantity.grid(row=4, column=1, padx=6, pady=3, sticky="ew")



                if self.PROGRAM_RUNNING == 0:
                    if self.Selected_Model == 'Trad':
                        self.label_bot_running = ctk.CTkButton(master=self.frame_action_form,
                                                               text="Trad is not supported, change model...",
                                                               text_color="White",
                                                               fg_color=Col_Panels_Elevated,
                                                               font=("Arial", 18))
                        self.label_bot_running.grid(row=5, column=0, padx=6, pady=6, sticky="ew", columnspan=3)
                    else:
                        self.button_save_sell = ctk.CTkButton(master=self.frame_action_form,
                                                              text="Sell Stock",
                                                              text_color="White",
                                                              fg_color=Col_Sell_Button,
                                                              hover_color=Col_Sell_Button_Hover,
                                                              font=("Arial", 18),
                                                              command=lambda: (
                                                                  setattr(self, 'PROGRAM_RUNNING', 1),
                                                                  setattr(self, 'Selected_Quantity', self.entry_quantity.get()),
                                                                  setattr(self, 'Selected_Ticker', self.combobox_ticker.get()),
                                                                  Bot_Action_Forms(self)))
                        self.button_save_sell.grid(row=5, column=0, padx=6, pady=6, sticky="ew", columnspan=3)
                elif self.PROGRAM_RUNNING == 1:
                    self.button_save_sell = ctk.CTkButton(master=self.frame_action_form,
                                                          text="Are you sure?",
                                                          text_color="White",
                                                          fg_color=Col_Sell_Button,
                                                          hover_color=Col_Sell_Button_Hover,
                                                          font=("Arial", 18),
                                                          command=lambda: (
                                                              setattr(self, 'PROGRAM_RUNNING', 2),
                                                              setattr(self, 'Selected_Quantity',
                                                                      self.entry_quantity.get()),
                                                              setattr(self, 'Selected_Ticker',
                                                                      self.combobox_ticker.get()),
                                                              Bot_Action_Forms(self)))
                    self.button_save_sell.grid(row=5, column=0, padx=6, pady=6, sticky="ew", columnspan=3)
                elif self.PROGRAM_RUNNING == 2:
                    self.label_bot_running = ctk.CTkButton(master=self.frame_action_form,
                                                        text="Bot is Now Running...",
                                                        text_color="White",
                                                        fg_color=Col_Panels_Elevated,
                                                        font=("Arial", 18))

                    if self.Selected_Model == 'Trad':
                        print('Selling Trad Stock is not supported...')
                    else:
                        trading_client = BotMain.Manager.alpaca_helper.GetTradingClient(getattr(BotMain.configML, f'CONST_ALPACA_KEY_{self.Selected_Model}'), getattr(BotMain.configML, f'CONST_ALPACA_SECRET_{self.Selected_Model}'))
                        BotMain.Manager.alpaca_helper.SellStock(trading_client, self.Selected_Ticker, self.Selected_Quantity)

                    self.label_bot_running.grid(row=5, column=0, padx=6, pady=6, sticky="ew", columnspan=3)
                    self.reset_form_variables()
                    print(f'{self.Selected_Quantity} Shares of {self.Selected_Ticker} have been successfully sold for model {self.Selected_Model}')
                    self.Page_Bot_Info()


        # Selected Action Forms Block
        Bot_Action_Forms(self)


        self.button_actions_run_bot = ctk.CTkButton(master=self.frame_action_buttons,
                                            command=lambda: (setattr(self, 'Selected_Action', 'Run_Program'), Bot_Action_Forms(self)),
                                            text='Run Program',
                                            text_color='white',
                                            fg_color=Col_Button,
                                            hover_color=Col_Button_Hover,
                                            border_color=Col_Borders,
                                            border_width=3,
                                            font=('Arial', 20))
        self.button_actions_run_bot.grid(row=0, column=0, padx=6, pady=3, sticky="ew", columnspan=2)

        self.button_actions_buy_stock = ctk.CTkButton(master=self.frame_action_buttons,
                                                    command=lambda: (setattr(self, 'Selected_Action', 'Buy_Stock'), self.reset_form_variables(), Bot_Action_Forms(self)),
                                                    text='Buy Stock',
                                                    fg_color=Col_Button,
                                                    hover_color=Col_Button_Hover,
                                                    text_color='white',
                                                    border_color=Col_Borders,
                                                    border_width=3,
                                                    font=('Arial', 20))
        self.button_actions_buy_stock.grid(row=1, column=0, padx=6, pady=3, sticky="ew", columnspan=2)

        self.button_actions_sell_stock = ctk.CTkButton(master=self.frame_action_buttons,
                                                      command=lambda: (setattr(self, 'Selected_Action', 'Sell_Stock'), self.reset_form_variables(), Bot_Action_Forms(self)),
                                                      text='Sell Stock',
                                                      fg_color=Col_Button,
                                                      hover_color=Col_Button_Hover,
                                                      text_color='white',
                                                      border_color=Col_Borders,
                                                      border_width=3,
                                                      font=('Arial', 20))
        self.button_actions_sell_stock.grid(row=2, column=0, padx=6, pady=3, sticky="ew", columnspan=2)

        self.button_actions_bot_information = ctk.CTkButton(master=self.frame_action_buttons,
                                                       command=lambda: (setattr(self, 'Selected_Action', 'Run_Program'), self.reset_form_variables(), self.Page_Bot_Info()),
                                                       text='⟵ Bot Information',
                                                       text_color='white',
                                                       border_color=Col_Borders,
                                                       border_width=3,
                                                       fg_color=Col_Button,
                                                       hover_color=Col_Button_Hover,
                                                       font=('Arial', 20))
        self.button_actions_bot_information.grid(row=3, column=0, padx=6, pady=3, sticky="ew", columnspan=2)


        # Horizontal Bots List Carousel
        horizontal_bots_list_height = int(self.winfo_screenheight() / 6)
        self.frame_bots_list = ctk.CTkFrame(master=self,
                                        fg_color=Col_Panels_Base,
                                        border_width=3,
                                        border_color=Col_Borders,
                                        height=horizontal_bots_list_height)
        self.frame_bots_list.grid(row=2, column=0, padx=0, pady=0, sticky="sew", columnspan=2)

        self.frame_bots_list.grid_propagate(False)
        self.frame_bots_list.grid_rowconfigure(0, weight=1)
        self.frame_bots_list.grid_columnconfigure(0, weight=1)

        self.horizontal_bots_list = ScrollableLabelButtonFrameHorizontal(master=self.frame_bots_list,
                                                               command=lambda: (setattr(self, 'Selected_Model', self.horizontal_bots_list.get_selected_item()), Bot_Action_Forms(self)),
                                                               label_text="List of Current Bot Models",
                                                               label_fg_color=Col_Header_Background,
                                                               orientation='horizontal'
                                                               )

        # Add the models to the buttons list
        for model in BotMain.models:
            model_name = model.__name__
            model_name = model_name.split('.')[-1]
            self.horizontal_bots_list.add_item(model_name)
        self.horizontal_bots_list.grid(row=0, column=0, padx=3, pady=3, sticky='nsew')


    def reset_form_variables(self):
        self.PROGRAM_RUNNING = 0
        self.Selected_Quantity = 0

    def fit_single_line(self, event):
        tb = event.widget
        # Leave ~24px padding for internal margins and scrollbar
        available_width = event.width - 24
        if available_width <= 20:
            return

        # Grab all lines and find the longest string
        lines = tb.get("1.0", "end-1c").splitlines()
        if not lines:
            return
        longest_line = max(lines, key=len)

        # Find the largest font size (between 6 and 40) that fits inside available_width
        best_size = 6
        for size in range(6, 41):
            test_font = CTkFont(family="Arial", size=size)
            longest_width = test_font.measure(str(longest_line))
            if longest_width <= available_width:
                best_size = size
            else:
                break

        tb.configure(font=("Arial", best_size))
###-



# Run
if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    app = App()
    app.mainloop()
