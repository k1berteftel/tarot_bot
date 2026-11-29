from aiogram_dialog import Dialog, Window
from aiogram_dialog.widgets.kbd import SwitchTo, Column, Row, Button, Group, Select, Start, Url, Back
from aiogram_dialog.widgets.text import Format, Const
from aiogram_dialog.widgets.style import Style
from aiogram_dialog.widgets.input import TextInput
from aiogram_dialog.widgets.media import DynamicMedia

from dialogs.user_dialog import getters
from utils.links import get_user_text_link

from states.state_groups import startSG, adminSG

user_dialog = Dialog(
    Window(
        DynamicMedia('media'),
        Const('Добро пожаловать 🌙\n\nЯ твоя личная ведьма-таролог 🔮\nПомогу разобраться в ситуации с помощью карт '
              'Таро — посмотрим чувства, отношения, деньги и то, что пока остаётся скрытым ✨\n\n'
              'Также могу провести ритуал, вернуть бывшего '  #<b>🎁 Бесплатный расклад — 1 раз в день!</b>\n\n
              'или сделать привязку к нынешнему партнёру ❤️'),
        Column(
            Button(Const('❤️ Диагностика отношений'), id='relation_rate_choose', on_click=getters.choose_rate),
            Button(Const('💔 Вернется ли бывший'), id='old_rate_choose', on_click=getters.choose_rate),
            #Button(Const('🎴 Одна карта'), id='one_card_choose', on_click=getters.one_card),
            Button(Const('🔮 Матрица судьбы'), id='matrix_choose', on_click=getters.choose_rate),
            #Button(Const('💰 Финансы и работа'), id='finance_rate_choose', on_click=getters.choose_rate),
            Button(Const('✨ Будущее на 3 месяца'), id='future_rate_choose', on_click=getters.choose_rate),
            Url(Const('🕯Ритуал'), id='ritual_url', url=Const(get_user_text_link(
                username=f'vedymasay',
                text='Здравствуйте, хочу провести ритуал'
            ))),
            # SwitchTo(Format('{sub_text}'), id='sub_menu_switcher', state=startSG.sub_menu),
            #Button(Const('🔮 Вопрос-ответ'), id='question_rate_choose', on_click=getters.choose_rate),
            SwitchTo(Const('📝Прочее'), id='help_switcher', state=startSG.help),
            Start(Const('Админ панель'), id='admin', state=adminSG.start, when='admin')
        ),
        getter=getters.start_getter,
        state=startSG.start
    ),
    # Window(
    #     Format('{text}'),
    #     Column(
    #         Button(Format('{sub_text}'), id='sub_switcher', on_click=getters.sub_switcher),
    #         SwitchTo(Const('⚠️Отключить подписку'), id='confirm_sub_off_switcher', state=startSG.confirm_sub_off),
    #     ),
    #     Back(Const('Назад'), id='back', style=Style(emoji_id="5388584622328131561")),
    #     getter=getters.sub_menu_getter,
    #     state=startSG.sub_menu
    # ),
    # Window(
    #     Const('Вы уверены что хотите отключить подписку?'),
    #     Column(
    #         Button(Const('Отключить'), id='turn_off_subscription', on_click=getters.turn_off_subscription)
    #     ),
    #     Back(Const('Назад'), id='back_sub_menu', style=Style(emoji_id="5388584622328131561")),
    #     state=startSG.confirm_sub_off
    # ),
    Window(
        Const('📝Тут вы можете ознакомиться с политикой конфиденциальности и пользовательским соглашением'),
        Column(
            Url(Const("🔗Политики конфиденциальности"), id='policy_url',
                url=Const('https://telegra.ph/Politika-konfidencialnosti-08-27-94')),
            Url(Const('🔗Пользовательское соглашение'), id='agree_url',
                url=Const('https://telegra.ph/Polzovatelskoe-soglashenie-08-27-70')),
        ),
        SwitchTo(Const('Назад'), id='back', state=startSG.start, style=Style(emoji_id="5388584622328131561")),
        state=startSG.help
    ),
)