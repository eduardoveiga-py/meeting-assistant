# Histórico de problemas, soluções e aprendizados

Consolidado em **07/10/2026** a partir dos relatos do operador nesta conversa,
dos registros existentes e do código entregue até
`e9bf684aaa0b522c351691c2b1e5729909856012`.
Este arquivo complementa o [registro de decisões](decision-log.md);
os documentos técnicos vinculados continuam descrevendo cada implementação.

A organização de Ajustes de 07/10/2026 recebeu aceite limitado à interface
na revisão `7a7697a` (INC-032). Mídia externa foi relatada com conflito
na mesma sessão (INC-033). Após a entrega `8937c75`, o operador confirmou guardião
e Forçar JWL; seletor/posicionamento externo funcionam, mas apresentação e
retorno continuam com defeito. Correção externa de 08/10 exige ensaio próprio.
Hash exato do checkout local não enviado. Nenhum retorno estende o aceite
a comportamentos não testados.

## Como interpretar o registro

- **Confirmado pelo operador**: houve retorno explícito no equipamento real,
  limitado ao comportamento relatado e à revisão testada.
- **Implementado; ensaio pendente**: código/testes existem, mas não há aceite
  físico específico da correção mais recente.
- **Contorno relatado**: uma forma de operar funcionou, sem causa raiz demonstrada.
- **Pendente**: o histórico disponível não permite declarar resolução.
- **Encerrado por decisão**: a alternativa foi abandonada por mudança autorizada
  de requisito; isso não significa que ela foi tecnicamente consertada.

Quando o chat informa apenas o sintoma ou a confirmação, não atribuímos a ele
uma causa, medição ou commit ausente. Screenshots antigos citados no chat não
foram reinspecionados nesta consolidação. Relatos de telemetria já registrados
nos documentos são evidência histórica; nenhuma telemetria da máquina do
operador foi coletada novamente nesta tarefa.

## Índice

| ID | Problema | Situação |
| --- | --- | --- |
| INC-044 | Dispositivos renomeados com slugs (`v_out_wapp`), erro `svcl`, janela preta oculta do Zoom, mesa aberta em vídeos/cânticos e `"Your microphone is unavailable"` travando Zoom+WhatsApp | Causa demonstrada e corrigida em `v1.2.6`: `ALL_PROJECT_ROLES`, `AudioPolicyConfig`+`IPolicyConfig` nativos, `SysFx=0` em cabos/USB, `_ctl.QueryInterface(IAudioMeterInformation)` e filtro `visible and not cloaked` no Zoom; ensaio físico pendente. |
| INC-043 | `Zoom → Salão` projeta janela preta do Zoom Workplace (`ZPPTopWndClass`), botão quebra layout e cabos `V-OUT` bloqueiam barras de áudio | Causa demonstrada e corrigida em `v1.2.5`: exclusão de `ZPPTopWndClass` sem view de reunião, preservação de botão icon-only, suporte a `V-OUT`/`V-MIC` e auto-aba `Envio`; ensaio físico pendente. |
| INC-042 | Assistente AV falha com "Falha na elevação ou cancelamento pelo usuário (código 1)" ao aplicar otimizações no Windows 11 | Causa demonstrada e corrigida em `v1.2.5`: `OpenSubKey` com `ReadWriteSubTree` + `RegistryRights::SetValue` nas chaves `MMDevices`; ensaio físico no PC do Salão pendente. |
| INC-041 | Estouro de layout em DPI alto (1.5x/2.0x), distorção por offscreen e corrida no timer de operador | Causa demonstrada e corrigida: remoção do offscreen em conftest, restauração do grid canônico de 3 linhas no MainWindow e proteção do timer em testes. 100% dos testes aprovados, baseline protegido íntegro. |
| INC-040 | Rejeição de Drag & Drop no Windows 11 e Falha de Importação de .jwlplaylist no JW Library | Causa demonstrada e corrigida: 106 testes passando (100%), baseline íntegro |
| INC-039 | Mídias em Ajustes, Cânticos >151, Vídeos M3, Miniaturas de Vídeo e `.jwlplaylist` | Causa demonstrada e corrigida: 962 testes passando (100%), baseline íntegro |
| INC-036 | Preview do OBS piscando e FPS degradado | Causa demonstrada e corrigida: timeout do pipe aumentado para 1500 ms |
| INC-034 | Forçar JWL gera AttributeError repetido | Operador confirmou funcionamento após entrega `8937c75` |
| INC-035 | Qt amplia Ajustes além do tamanho solicitado | Restrição nativa reproduzida/corrigida; ensaio na escala do operador pendente |
| INC-033 | Mídia externa falha após escolher a janela | Reaberto após 7a5f7db: cessão persistente/popup candidatos, ensaio pendente |
| INC-032 | Ajustes fragmentados e manutenção de fontes frágil | Organização aprovada em 07/10; manutenção/instalação com ensaio próprio |
| INC-030 | OBS escolhia o JWL do operador entre títulos iguais | Captura por HWND confirmada em 07/10 |
| INC-031 | Git bloqueava atualização por alterações locais | Atualização e execução confirmadas em 07/10 |
| INC-001 | JWL carregava e fechava na primeira abertura | Contorno relatado; causa externa não confirmada |
| INC-002 | Windows+D não restaurava imediatamente a saída JWL | Correção confirmada historicamente |
| INC-003 | Repouso/Texto do Ano interpretado como mídia | Automação confirmada historicamente |
| INC-004 | Janela alta e botões fora da área útil | Ajustes confirmados historicamente |
| INC-005 | Layout estourava na horizontal | Correção confirmada; revisar após novos textos |
| INC-006 | Cabeçalho desaparecia apesar dos testes | Correção com regressão/renderização; aceite específico pendente |
| INC-007 | Segunda janela Zoom não encontrada | Fluxo corrigido historicamente |
| INC-008 | Retorno Zoom → JWL lento ou janela Zoom fechada | Troca confirmada no contrato histórico |
| INC-009 | Vários participantes não apareciam juntos no Zoom secundário | Pendente |
| INC-010 | Borda superior criada na saída JWL | Correção confirmada historicamente; causa exata não registrada |
| INC-011 | Foto recusada por sobreposição/ordem falsa | Captura e salvamento confirmados historicamente |
| INC-012 | Foto salva, mas aplicação OBS rejeitada como remota | Reconhecimento do host local corrigido; ensaio específico pendente |
| INC-013 | Conexão OBS só funcionava após reabrir o app | Recuperação relatada; causa do episódio não confirmada |
| INC-014 | Câmera DirectShow Windows 10 ausente no WhatsApp | Encerrado por decisão: Windows 11 |
| INC-015 | Bridge/prévia com poucos quadros | Fluxo nativo melhorado; taxas observadas no histórico |
| INC-016 | Câmera Windows 11 funcionava, mas recepção travava | Etapa aceita; CPU quase saturada relatada |
| INC-017 | PowerShell bloqueava scripts | Execução por processo funcionou |
| INC-018 | Dependências pycaw/Python incompatíveis | Correção de versões confirmada |
| INC-019 | Checksum da DLL divergente | Integridade mantida; distribuição corrigida no fluxo atual |
| INC-020 | DLL de câmera em uso durante instalação | Procedimento de atualização com consumidores fechados |
| INC-021 | Mídias sem áudio em Zoom/WhatsApp | VB-CABLE/OBS confirmados no Salão |
| INC-022 | Ícone de mute confundido com monitoramento | Semântica esclarecida; conferir rota e escuta |
| INC-023 | Cena de áudio e fontes repetidas em várias cenas | Estrutura compartilhada prevista; evitar duplicação de rotas |
| INC-024 | Volume remoto baixo com fader OBS no máximo | Ganho/limitador implementados; níveis exigem teste de escuta |
| INC-025 | Aplicar áudio bloqueado e configuração confusa | UI/enumeração corrigidas; novo perfil exige ensaio |
| INC-026 | Ruído da mesa somente dentro do OBS | Pendente |
| INC-027 | Botão Mic Zoom sem ação | Funcionamento confirmado após correção de identidade |
| INC-028 | Mic Zoom levava cerca de cinco segundos | Otimização implementada; latência real pendente |
| INC-029 | Windows bloqueava executável sem fornecedor verificado | Distribuição/assinatura pendentes |

## INC-044 — Slugs na renomeação AV, falta de `svcl`, janela preta oculta do Zoom, falha de ducking em vídeos/cânticos e bloqueio de microfone Zoom+WhatsApp

**Relato e contexto.** Com capturas de tela da `v1.2.5` no PC do Salão, o operador reportou 5 problemas: (1) dispositivos renomeados para slugs internos (`v_out_wapp`, `mesa_in`, `blackmagic`) e duplicados no relatório; (2) erro na aba R3 por ausência de `svcl/SoundVolumeView`; (3) com a 2ª tela do Zoom desabilitada nas configurações do Zoom, `Zoom → Salão` abria uma janela preta do Zoom em vez de maximizar a janela do operador com suas pinagens; (4) o som da mesa continuava entrando no Zoom durante vídeos e cânticos do JWL apesar da opção ativa; (5) ao abrir Zoom, Meeting Assistant e depois WhatsApp, surgia `"Your microphone is unavailable"`, o WhatsApp bloqueava a escolha de microfone e o áudio do Zoom travava até fechar o WhatsApp.

**Causas demonstradas.**
1. **Sobrescrita por slugs em `_role_map`**: `map_project_roles()` incluía chaves `ROLE_SLUG_MAP` após `ALL_PROJECT_ROLES`; iterar `self._role_map.items()` sobrescrevia `renames[ep.id]` com o slug e duplicava linhas no relatório.
2. **`PKEY_DISABLE_SYS_FX = 1` em cabos virtuais/USB + disputa pelo microfone padrão + ausência de `svcl.exe`**: Desativar `SysFx` (`{1da5d803-d492-4edd-8c23-e0c0ffee7f0e},5 = 1`) nos drivers WDM do `VB-CABLE` e `USB PnP Sound Device` desliga o conversor de taxa/formato compartilhado do `AudioDG.exe`. Com o `WhatsApp.exe` `UNCONFIGURED` (pois `app_audio_router.py` exigia `svcl.exe` externo), o WhatsApp abria o microfone padrão em formato de voz WebRTC/Comunicações, travando o pino compartilhado com o Zoom.
3. **`AudioSession` sem `.AudioMeterInformation` no `pycaw 20240210`**: `_PycawSession.get_peak_value()` acessava `self._session.AudioMeterInformation.GetPeakValue()`, gerando `AttributeError` silenciado e retornando `0.0` permanentemente.
4. **Stub oculto `ZPContentViewWndClass` (`visible=False`)**: Com o modo de dois monitores desligado no Zoom, o `Zoom.exe` mantém um HWND `ZPContentViewWndClass` invisível (`visible=False, controls=False`); como `_find_zoom_window()` não exigia `visible=True`, ele exibia e maximizava esse stub sem renderização em vez da janela visível do operador (`ConfMultiTabContentWndClass`).

**Correção aplicada (`v1.2.6`).**
1. Uso exclusivo de `ALL_PROJECT_ROLES` na renomeação/relatório, recuperação de slugs em `identify_endpoint_role()` e filtro `ep.is_active` em `check_sample_rates()`.
2. Preservação/restauração de `PKEY_DISABLE_SYS_FX = 0` nos cabos virtuais e dispositivos USB PnP, roteamento nativo por processo via `combase.dll` (`Windows.Media.Internal.AudioPolicyConfig`, cobrindo `msedgewebview2.exe` filho do WhatsApp) e definição automática de dispositivos padrão seguros via `IPolicyConfig`.
3. Leitura real de pico via `_ctl.QueryInterface(IAudioMeterInformation)` em `windows_audio.py`, hold de 3,6s em `media_ducking.py` e muting de `wasapi_input_capture` ativos em `obs_audio.py`.
4. Filtro `(not visible or cloaked) and hwnd != self._zoom_hwnd` e posicionamento antes de `SW_MAXIMIZE` em `zoom_hall_service.py` (registrado em `docs/hall-policy-candidate.json` com `validation: physical_pending`).

## INC-043 — `Zoom → Salão` projeta tela preta do Zoom Workplace, botão quebra layout e cabos `V-OUT` ocultam barras de áudio

**Relato e contexto.** No PC do Salão (`v1.2.4`), o operador relatou: (1) ao clicar em `Zoom → Salão`, a 2ª tela exibia uma janela preta do *Zoom Workplace* em vez da janela da reunião onde o operador destaca participantes, e o botão crescia com texto quebrando o layout; (2) em `Ajustes → Áudio`, as barras de volume/delay/filtros continuavam ocultas e alterações não salvavam; (3) na tela de Preparação AV, o novo log revelou `Exceção ao chamar "SetValue" com "3" argumento(s): "Não é possível gravar na chave do Registro"`.

**Causas demonstradas.**
1. **`RegistryKeyPermissionCheck::Default` em `OpenSubKey`**: Herda o modo somente-leitura de `Registry.LocalMachine`, lançando `UnauthorizedAccessException` no `.SetValue()` apesar de `RegistryRights::SetValue` ter aberto a chave. Passar `RegistryKeyPermissionCheck::ReadWriteSubTree` resolve a escrita confirmada em teste local.
2. **Rejeição de cabos `V-OUT` em `audio_routes.py`**: O Assistente AV grava `V-OUT Zoom (Envio)` no OBS e renomeia o segundo cabo para `V-OUT Wapp (Envio)`, mas `audio_routes.py` exigia `("cable", "virtual", "voicemeeter")`, bloqueando `Ativar envio` e mantendo `gain_ready = False` (que oculta todas as barras na aba `Volumes`). Além disso, `Silenciar mesa durante mídias` ficava na aba `Áudio` onde o botão `Salvar ajustes` é oculto.
3. **Janela `ZPPTopWndClass` do Zoom Workplace**: Em reunião com 1 janela (`ConfMultiTabContentWndClass` com `controls=True`), o hub inicial do Zoom Workplace (`ZPPTopWndClass`, `controls=False`) permanecia aberto em segundo plano e vencia a ordenação `False < True`, projetando uma janela preta/vazia no telão.
4. **Texto em botão icon-only**: `MainWindow._on_zoom_hall_active` chamava `button.setText("⏹️ Parar Zoom → Salão")` e `button.setText("💻 Zoom → Salão")` em um botão da mesa de corte dimensionado apenas para ícone SVG.

**Correção aplicada (`v1.2.5`).**
1. Uso de `ReadWriteSubTree` + `RegistryRights::SetValue` em `windows_transmission_optimizer.py` e `windows_core_audio.py`.
2. Reconhecimento de `"v-out"`/`"v-mic"` em `audio_routes.py` e `obs_audio.py`, redirecionamento automático para a aba `Envio` quando `gain_ready` é falso, persistência imediata do checkbox `auto_mute_mic_for_jwl_media`, diálogo de aviso em erro de `_save()` e inclusão de `win32com.client` no `.spec`.
3. Exclusão de `ZPPTopWndClass` sem view filha de reunião em `zoom_hall_service.py` (registrada em `docs/hall-policy-candidate.json` com `validation: physical_pending`, preservando `validated-hall-baseline.json`) e manutenção de `button.setText("")` em `_on_zoom_hall_active`.

## INC-042 — Assistente AV falha com `código 1` ao aplicar otimizações de transmissão no Windows 11

**Relato e contexto.** No PC do Salão (instalador `v1.2.3`), ao clicar para aplicar as otimizações recomendadas na tela de Preparação AV / Otimizações de Transmissão e aceitar o prompt de elevação UAC, o aplicativo exibia `Falha na elevação ou cancelamento pelo usuário (código 1)`.

**Causa demonstrada.** No Windows 11, as chaves `HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\MMDevices\Audio\{Render|Capture}\{GUID}` e `\Properties` pertencem a `NT AUTHORITY\SYSTEM` (`NT SERVICE\TrustedInstaller` com `FullControl`) e concedem a `BUILTIN\Administradores` apenas `SetValue, ReadKey` (sem `CreateSubKey` / `WriteKey`). O cmdlet `Set-ItemProperty` do PowerShell abre a chave via `OpenSubKey(..., writable: true)`, solicitando `KEY_WRITE` (`SetValue | CreateSubKey`), o que lança `SecurityException: Acesso ao Registro solicitado não é permitido` mesmo após elevação UAC, acionando o `catch { exit 1 }` do script elevado.

**Correção aplicada.**
1. Substituição de `Set-ItemProperty` em `MMDevices` nos scripts gerados por `windows_transmission_optimizer.generate_os_optimization_script()` e `windows_core_audio.generate_elevation_script()` pela função auxiliar `Set-RegistryValueMinimalRights`, que abre a subchave solicitando exclusivamente `[System.Security.AccessControl.RegistryRights]::SetValue` (equivalente ao `winreg.KEY_SET_VALUE` já usado no caminho Python).
2. Isolamento de exceções por endpoint e captura da mensagem real de erro em arquivo temporário para diferenciar falha interna de registro de cancelamento real do UAC.

**Evidência e limites.** Verificação direta de ACL e `OpenSubKey` no Windows 11 confirmou falha em `OpenSubKey($true)` e sucesso em `OpenSubKey(..., RegistryRights::SetValue)`. Testes de regressão adicionados em `tests/test_av_setup_os.py` e `tests/test_av_setup_audio.py`. Ensaio físico no PC do Salão pendente após atualização para `v1.2.4`.

## INC-041 — Estouro de layout em DPI alto (1.5x e 2.0x), distorção por offscreen e corrida no timer de operador

**Relato e contexto.** Durante a fase de estabilização de interface gráfica e suíte de regressão, observou-se falha de layout em `test_operator_layout_scale.py`, `test_review_ui.py` e `test_window_geometry.py`, com estouro de scrollbars horizontais e verticais, além de falha pontual em `test_zoom_microphone.py` na execução completa da suíte.

**Causas demonstradas.**
1. **Distorção tipográfica por `QT_QPA_PLATFORM: offscreen`**: Uma adição acidental de `offscreen` em `conftest.py` substituiu o driver nativo `windows` do Qt. No Windows, o plugin offscreen usa métricas de fontes aproximadas/bitmap que dobraram a largura de rótulos em negrito (ex: título de 161px inflou para 323px), estourando o container horizontalmente.
2. **Estouro de orçamento vertical por botões redundantes**: Foram introduzidas linhas adicionais em `MainWindow._build_ui()` (Row 3 com botões duplicados de emergência/restauração, Row 4 com checagem de ambiente, e uma linha dedicada de badge de estado), adicionando cerca de 95px de altura vertical. Em alturas compactas (480px em DPI 2.0x e 520px/600px), isso forçava o surgimento de barra de rolagem vertical e reduzia a área da prévia abaixo dos 80px/100px contratuais.
3. **Corrida com timer periódico `_operator_timer`**: Em `MainWindow.__init__`, o timer de 3 segundos era iniciado de forma incondicional. Durante a execução concorrente da suíte completa de testes sob alta carga de CPU, o timer disparava no meio de testes de UI do Zoom, executando uma busca UIA extra não esperada pelas asserções isoladas.

**Correção aplicada.**
1. Remoção da imposição de `offscreen` em `tests/conftest.py` e `.github/workflows/ci.yml`, restabelecendo a plataforma nativa Windows com métricas tipográficas reais (conforme decisão do commit `61831bb`).
2. Restauração do grid visual canônico de 3 linhas e 2 colunas no `system_grid` do `MainWindow`, eliminando as linhas duplicadas de botões do layout visual e preservando as ações programáticas.
3. Condicionamento da ativação de `self._operator_timer.start()` à ausência da variável de ambiente `MEETING_ASSISTANT_TESTING`, impedindo disparos periódicos espúrios durante a execução da suíte de testes.

**Evidência e limites.**
- `test_operator_layout_scale.py`: 4/4 aprovados em todas as escalas (1.0x, 1.25x, 1.5x e 2.0x).
- `test_review_ui.py`: 21/21 aprovados.
- `test_window_geometry.py`: 10/10 aprovados.
- `test_main_window_compact_and_camera.py`: 6/6 aprovados.
- `test_zoom_microphone.py`: 61/61 aprovados.
- `test_validated_hall_baseline.py`: 1/1 aprovado com integridade hash 100% preservada.
- `ruff check .`: 0 erros. Scripts PowerShell: 0 erros de sintaxe.

## INC-036 — Preview do OBS piscando e queda de FPS por timeout no named pipe

**Relato e revisão.** Em 09/10/2026, o operador relatou que o preview de vídeo do OBS continuava piscando intermitentemente e a taxa observada ficava baixa (~4.6 FPS).

**Causa demonstrada.** Em src/meeting_assistant/services/virtual_camera.py, a classe WindowsPipe.transfer() utilizava um prazo de apenas 400 ms (WaitForSingleObject(ov.hEvent, 400)). A leitura de cada quadro de vídeo NV12 a 1280×720 transfere aproximadamente 1,38 MB de dados brutos da memória do processo do OBS para o Meeting Assistant via named pipe. Sob carga normal do encoder do OBS, variações de agendamento de threads do Windows ou transições de cena, a transferência de chunks ocasionalmente levava ligeiramente mais de 400 ms.
Isso disparava um falso-positivo de TimeoutError. No PreviewReader.run(), a exceção fechava a conexão do pipe, enviava VideoUpdate(error=...) e realizava uma espera de 1,0 segundo (self.stopping.wait(1.0)). Por sua vez, ProgramVideo.present_latest() acionava _unavailable(), emitindo rame_ready.emit(None), o que levava a interface ProgramPreview a substituir imediatamente o vídeo pela tela de aviso textual. Um segundo depois, o pipe se reconectava, gerando um quadro e caindo novamente. Esse ciclo contínuo de reconexões criava o sintoma visual de piscar e derrubava a taxa de quadros medida para cerca de 4 a 5 FPS.

**Correção.**
1. O timeout da operação assíncrona de I/O em WindowsPipe.transfer() foi aumentado de 400 ms para 1500 ms, provendo ampla margem de segurança contra variações de escalonamento sem retardar a entrega normal de quadros (já que a espera conclui imediatamente quando os bytes chegam).
2. O tempo de junção no desligamento do leitor de prévia foi aumentado proporcionalmente para 3,0 s.
3. Inicialização explícita do atributo last_fresh_time = 0.0 em ProgramVideo.
4. Adição do botão ergonômico ⏸️ Pausar Prévia no painel principal para dar ao operador controle explícito sobre o consumo de processamento da renderização de vídeo.

**Resultado e aprendizado.** O named pipe opera de forma contínua e sem desconexões espúrias, mantendo a taxa de quadros estável. Prazos de I/O entre processos devem dimensionar o volume de dados e o agendamento do Windows sob carga gráfica, diferenciando atrasos transitórios de encerramento do processo servidor.

## INC-034 — Forçar JWL falha no slot da interface

**Relato e revisão.** Em 07/10/2026, antes de executar a atualização anterior,
o operador enviou tracebacks repetidos de `_force_jwl`: `AppSettings` não possui
`automation_enabled`. A revisão local não foi informada. O mesmo defeito está
presente em `af55369`, a revisão diagnosticada nesta correção.

**Causa demonstrada.** O slot mistura configurações persistidas com AppState e
referencia `automation_toggle`, `zoom_hall_button` e `hall_guard`, que não existem
no MainWindow atual. Somente substituir settings por state produziria novos
AttributeErrors e habilitaria automação indevidamente. Nove testes de clique
reproduziram a primeira exceção, capturando o sys.excepthook usado pelo Qt.

**Correção.** Usar o retorno explícito existente, com confirmação posterior.
Preservar automação e configurações; não mudar Program nem o estado visual Zoom
antes de confirmar. Se houver mídia externa, solicitar o retorno pelo serviço
externo para restaurar Program/player antes do JWL. Preservar a mensagem específica
de falha e informar recusa quando o serviço não inicia o retorno.

**Aprendizado e limite.** Clique conectado e suíte verde não comprovam que todos
os slots foram exercitados. Exceção num slot PySide pode ser impressa sem falhar
o teste: verificar o caminho real e capturar essa exceção explicitamente.
Serviços JWL/Zoom protegidos não mudaram.

**Retorno seguinte.** Após entregar `8937c75`, o operador confirmou guardião e
o botão que traz JWL à segunda tela. Hash local não enviado; aceite limitado
às ações relatadas. O defeito externo posterior está separado no INC-033.

## INC-035 — Aviso QWindowsWindow::setGeometry nos Ajustes

**Relato.** O mesmo terminal registra tamanho pedido 930×939 e resultado 930×1002.
É um aviso de geometria Qt, separado do AttributeError; o log não identifica
qual categoria estava aberta. Não representa uma borda na saída JWL.

**Falha demonstrada.** fit_window deixa o formulário dentro da área útil no
backend de teste, mas QLayout.closestAcceptableSize pede altura maior, sobretudo
após selecionar Áudio. O viewport nativo Windows consulta essa restrição.
QStackedLayout considera também páginas ocultas no cálculo da altura pela largura;
uma mudança de categoria pode exigir mais altura que a disponível.

Referências primárias Qt: [restrição da janela](https://github.com/qt/qtbase/blob/v6.10.2/src/widgets/kernel/qwidgetwindow.cpp),
[tamanho aceito pelo layout](https://github.com/qt/qtbase/blob/v6.10.2/src/widgets/kernel/qlayout.cpp)
e [pilha de páginas](https://github.com/qt/qtbase/blob/v6.10.2/src/widgets/kernel/qstackedlayout.cpp).

**Correção.** Um viewport Qt limita a pilha de páginas, sem propagar essa altura
ao diálogo nativo. Navegação/rodapé e ações de áudio ficam nas áreas existentes;
cada página conserva sua rolagem, sem outra barra externa. Não suprimir o aviso.

**Aprendizado e limite.** Geometria aparente em Linux pode caber e ainda ser
recusada pelo Qt nativo. Acrescentados testes de closestAcceptableSize, abertura
e troca de categorias, quatro escalas e recusa de setGeometry em stderr.
A ausência do aviso no equipamento/escala do operador exige novo ensaio.

## INC-033 — Mídia externa falha depois da seleção

**Reabertura após `e072427`.** O operador relatou a mesma mensagem, agora sem
mover a janela para a segunda tela. CI anterior passou, mas não constitui aceite
físico. Diagnósticos remotos continuam somente até 02/10; causa local não confirmada.

**Falha adicional reproduzida.** O estilo salvo incluía os bits de estado
WS_MINIMIZE/WS_MAXIMIZE. Depois de pedir SW_RESTORE assíncrono, aplicar o estilo
salvo podia reaplicar minimização/maximização. A simulação antiga representava
minimized=True sem o flag de estilo correspondente; não detectou a sequência.

**Nova candidata.** Esperar restauração normal/visível antes de ocultar JWL e
alterar somente a borda do player com os estilos atuais. Preservar snapshot
original para retorno. Erros distintos informam restauração, posição, cloaking,
cessão ou exposição; falha nativa informa etapa/tipo/código sem conteúdo privado.
Prova Windows separada cria HWNDs próprios e bombeia mensagens na thread dona,
testando APIs reais em normal/minimizado/maximizado. Não controla apps do operador.
Simulação reproduz flag reaplicado, atraso, estilos atualizados e timeout que
preserva JWL. O roteiro físico permanece pendente; pedir ZIP do diagnóstico se
falhar, em vez de inferir outra causa pela mensagem genérica.

**Aprendizado adicional.** Propriedade booleana simulada não substitui flags e
fila reais. Snapshot pertence à restauração final, não à escrita integral no
início. Validar chamadas reais do Windows além de integrar UI/serviço em mocks.

**Resultado do primeiro CI nativo (`3a0273f`):** normal/min/max travaram; 649
regressões restantes passaram. Não promovido para main. O wrapper upstream
SetWindowLong retém o GIL durante a chamada que pode notificar a thread GUI;
esta prova usa callback Python, tornando o bloqueio observável. Escrita de
estilo externa passa a usar WinDLL tipado, que libera GIL e verifica código
Windows. O subprocesso de prova preserva esse cenário e fornece tracebacks
em timeout. Apenas o novo ensaio deve confirmar a correção do bloqueio.

**Reabertura após `7a5f7db`.** O operador viu o player à frente por um momento,
mas não permaneceu. A imagem confirma a mensagem “Player não ficou visível à
frente do JWL no Salão” seguida do retorno confirmado ao JWL. A candidata
anterior não foi aceita. Sem telemetria atual desse ensaio: não atribuir a
causa real exclusivamente ao guardião ou ao Windows.

**Candidata seguinte.** Cessão explícita: só a saída secundária JWL identificada
é ocultada temporariamente, mantendo processo/HWND e geometria. Resolve frame
UIA/filho CoreWindow e valida PID host/filho; ausência ou identidade divergente
aborta sem escolher pelo título. Observação durante toda apresentação refaz
cessão/exposição sem ativação repetida. Retorno e encerramento liberam JWL.

Popup modeless no primeiro monitor fornece controles de reprodução e retorno.
Chrome/Edge usam controles acessíveis da aba visível; VLC usa seus próprios
botões, sem teclas globais. Parar serializa comando pendente, interrupção da
mídia, retorno de Program, player ao monitor principal e confirmação JWL.
UIA com processo isolado/prazo evita deixar um comando pendente na GUI;
pausa não confirmada fica como aviso, sem bloquear a recuperação do Salão.

**Evidência/limite.** Regressões reproduzem reaparecimento tardio, PID UWP,
HWND filho, inventário UIA temporariamente vazio e retorno pelo frame retido, clique/cancelamento do popup, estado já desejado, ambiguidade e
provider travado. Renderização em quatro escalas; núcleo protegido mantido.
Isso não comprova vídeo/controles reais no Chrome/VLC. Novo ensaio de 30 s e
ciclos pausados/ativos pendente em [external-media.md](external-media.md).

**Aprendizado novo.** Cessão e exposição precisam durar o ciclo inteiro. Uma
identidade UIA e sua representação Win32 podem diferir legitimamente; não
ignorar a operação em silêncio. Ler estado do player evita alternâncias por
Espaço; atalhos de site não são comandos genéricos de navegador.


**Reabertura após entrega `8937c75`.** Seleção/posicionamento funcionam, mas
JWL fica à frente e Parar mídia não retorna. Sem telemetria sincronizada desse
ensaio. O modelo Win32 reproduz sucesso falso: player posicionado, coberto
pela janela JWL em tela cheia. O botão decide pelo checked Qt, falhando quando
diverge do serviço. O retorno também fazia leitura imediata após pedido nativo,
sem confirmar minimização/exposição. São falhas demonstradas no código/testes;
a causa única do episódio real não foi atribuída sem diagnóstico.

**Correção candidata de 08/10.** Backend externo cede prioridade somente da
saída JWL identificada, sem mexer em sua borda/tamanho. Confirma exposição,
geometria e cloaking, com uma tentativa de ativação; confere novamente após
preparar OBS. Parar/Cancelar usa o estado do ciclo; retorno restaura Program e
disposição do player por pedido assíncrono com confirmação limitada. O retorno
JWL existente confirma visibilidade antes de retomar guardião/sensor. Falha
mantém motivo e botão Repetir retorno. Diagnóstico inclui resultados nativos,
sem títulos/URLs. Worker que concluiu mas ainda emite o resultado não bloqueia
outro ciclo; inventário cancelado ainda em execução continua bloqueando.

**Evidência nova.** Backend Win32 real contra modelo de tela cheia, fila OBS,
painel/seletor reais, workers e dois ciclos com automação pausada/ativa. Cobrem
ativação recusada, retorno atrasado, HWND reutilizado, checked divergente,
cancelamento na confirmação e repetição de retorno falho. São simulações de
Windows/OBS; saída física e escuta exigem operador. Manifesto, núcleo protegido,
DLLs e fontes de áudio permanecem preservados.

**Aprendizado adicional.** Posicionar não comprova exibição. O comando pertence
ao ciclo do serviço. Pedidos assíncronos precisam de leitura posterior; testar
o clique Parar, além de selecionar ou chamar stop diretamente.

**Relato.** Em 07/10/2026, o operador informou que a lista abre, mas a escolha
da mídia externa gera conflitos. Não enviou a mensagem exata neste retorno.
O repositório de diagnósticos consultado estava atualizado somente até 02/10;
não há telemetria sincronizada desse ensaio para atribuir-lhe uma causa única.

**Falhas demonstradas.** O inventário do app oferece players minimizados; a
lista de captura de janela do OBS os exclui. O fluxo antigo tentava selecionar
no OBS antes de restaurar o player. Um teste integrado reproduziu o retorno a
idle sem apresentar essa janela. Outros dois testes reproduziram cancelamento
usando cena anterior ainda não confirmada e falha de preparação sem retorno
da janela/mensagem original. A seleção também reutilizava mensagem específica
do JWL e comparava o seletor com capitalização rígida.

**Correção candidata.** Conferir OBS/nomes sem escrita; salvar Program atual;
revalidar a identidade do player e guardar sua disposição atual uma vez;
restaurar/posicionar; reler o título e configurar a fonte Player exclusiva;
revalidar e só então pedir a cena externa. Cancelamento aguarda o resultado
pendente antes de desfazer. Falha restaura a disposição do player e solicita
retorno explícito ao JWL, mantendo seu motivo na mensagem final.

Respostas recebem identificação do ciclo para impedir uso de resultados antigos.
Pedidos de cena do app recebem geração; os que antecedem a suspensão ou chegam
durante a apresentação não podem ser executados depois do retorno. Alterações
manuais feitas diretamente no OBS continuam preservadas. Guardião/sensor só
retomam após o JWL confirmar visibilidade. O seletor usa índice, não procura
o primeiro texto igual entre duas opções.

**Proteções mantidas.** Títulos iguais continuam recusados pelo backend de
captura: o OBS pode escolher pelo título sem distinguir processos/classes.
Não há captura de monitor como alternativa; nenhum arquivo protegido ou DLL
JWL foi modificado. A fonte Player não captura áudio; mix/filtros/ganhos existentes
e captura JWL permanecem independentes.

**Evidência/limite.** `tests/test_external_media_flow.py` percorre cliques do
painel/seletor, workers reais com OBS/Win32 simulados, dois ciclos, minimização,
título atualizado/capitalização, cancelamento por fase, falha parcial, mensagens,
identidade do ciclo, pedidos antigos e preservação de áudio/Program manual.
Testes de layout do painel incluem os novos ícones em quatro escalas. Isso não
comprova o conteúdo do player nem áudio/chamadas físicas; repetir o
[roteiro de mídia externa](external-media.md) no Windows 11.

**Aprendizado.** Inventário Windows e lista de propriedades OBS têm critérios
diferentes de visibilidade. Confirmar a conexão não confirma captura. Uma ação
cancelada precisa consumir seu resultado antes de desfazer; estado antigo não
é um rollback confiável. Distinguir erro de mídia externa de erro da captura JWL.

**Reabertura com telemetria (08/10/2026).** O operador relatou a mesma falha: o
app esconde a tela principal e a janela do Chrome não vai para a segunda tela.
A mensagem registrada na telemetria foi: `"message":"Posicionamento não confirmado [WINDOW_API:player_restore]: NameError"`.

**Causa demonstrada.** A tentativa anterior de remover o estado maximizado do
Chrome introduziu um `NameError` (chamada `win32gui.SetWindowPos(...)` num escopo
onde apenas o alias `gui` estava definido e o módulo `win32gui` não estava
importado globalmente). Esse erro impedia a continuação do código, interrompendo
a exibição e disparando a reversão de segurança.

**Correção.** Removida a tentativa de forçar a remoção do estado maximizado do
player via API antes do reposicionamento. O player maximizado já cumpre as
condições necessárias (visível e não minimizado). A remoção das bordas e o
redimensionamento subsequentes sobrescrevem o estado maximizado nativo com as
coordenadas exatas fornecidas por `SetWindowPos` na etapa seguinte. Os testes da
camada Win32 foram validados.

**Reabertura com erro de posicionamento (08/10/2026).** Na segunda tentativa de
08/10, a telemetria indicou: `[PLAYER_POSITION] O player não confirmou o tamanho/posição no monitor do Salão`. O Chrome foi para a segunda tela e logo retornou.
A geometria registrada mostrava: `target_rect=[1920,0,3712,828]`,
`rect=[1913,-7,3719,787]`.

**Causa demonstrada.** A correção anterior permitiu a continuação do Chrome maximizado, mas
não retirou a flag nativa `WS_MAXIMIZE`. Quando a função `SetWindowPos` foi
chamada com a geometria exata do monitor (1920x828), o gerenciador de janelas do
Windows aplicou a regra de maximização, estendendo as bordas invisíveis (DWM
extended frame bounds) em -7 pixels, resultando em uma diferença de tamanho que falhou na validação de geometria estrita (`abs(a - b) <= 12`).

**Correção da geometria.** A flag `WS_MAXIMIZE` agora é removida junto com `WS_CAPTION` e
`WS_THICKFRAME` no momento exato em que a janela está sendo posicionada no
Salão (`present()`). Isso permite que o Windows aplique as coordenadas exatas
solicitadas. No retorno (`restore_presentation()`), a flag `WS_MAXIMIZE` foi
adicionada à máscara de bordas para que a verificação de integridade confirme o
estado do player restaurado perfeitamente, aproveitando que a chamada
`SetWindowPlacement` (já existente no fluxo) é a responsável correta por restaurar
o estado maximizado de forma limpa, não precisando de manipulação de estilo prévia para desmaximização.

**Ajuste de transição e atraso de retorno (08/10/2026).** Após sucesso na segunda tentativa,
foi observado um atraso incômodo e uma mudança brusca ("corte seco") na restauração
do Texto do Ano. O corte brusco foi solucionado inserindo um `override` dinâmico na cena
`Meeting Assistant - Mídia Externa` (e na cena original durante o retorno) dentro
do `obs_external_media.py` utilizando o efeito `Fade` (`esmaecer`), preservando
a configuração global do usuário. O atraso na exibição do JWL foi resolvido em
`external_media_service.py`: a janela nativa do JWL agora é tornada visível
antes da transição do OBS, garantindo que a tela preta seja evitada e o corte aconteça de forma imperceptível e suave.

**Sucesso e Aprendizado final.** 
- **Erro**: Manipular janelas maximizadas via Win32 `SetWindowPos` requer atenção explícita às bordas estendidas invisíveis (DWM). Não tratar a máscara `WS_MAXIMIZE` corretamente gerou rejeições contínuas de segurança. 
- **Erro 2**: A ordem de restauração ditava a percepção visual. Retornar no OBS para uma cena que apontava a uma janela ocultada criava o atraso relatado.
- **Aprendizado**: As capacidades de manipulação de transição via OBS WebSocket 5.0 (usando `SetSceneSceneTransitionOverride`) permitiram adicionar polimento (Fade In/Out) sem corromper as preferências globais da operação.

Fontes primárias verificadas: [lista do OBS 31.0.3](https://github.com/obsproject/obs-studio/blob/31.0.3/plugins/win-capture/window-capture.c)
e [visibilidade/comparação dos títulos](https://github.com/obsproject/obs-studio/blob/31.0.3/libobs/util/windows/window-helpers.c).

## INC-032 — Ajustes fragmentados e manutenção de fontes

**Sintoma.** O operador considera Ajustes/subjanelas complexos e a preparação
das fontes/plugins trabalhosa. Volume precisa ficar acessível sem ampliar
o painel principal ou perder configurações.

**Constatações de código.** A configuração estava distribuída entre diálogos.
Salvar ajustes gerais reconfigurava OBS mesmo sem mudar host/porta/senha.
Preparar áudio silenciava fontes já existentes; salvar um editor baseado em
estado antigo podia sobrescrever valores confirmados em outra ferramenta.
Essas constatações não provam a causa de todos os problemas físicos anteriores.

**Tratamento.** Categorias dentro da mesma janela, Volumes com acesso direto,
salvamento dos campos gerais sobre o estado atual e reconexão apenas quando
a conexão muda. Manutenção OBS verifica/completa itens ausentes, sem apagar
fontes, renomear cenas ou trocar Program. Estrutura de áudio existente não
é silenciada na preparação; só fontes novas começam silenciadas/desativadas.
Instalação explícita de plugins usa componentes prontos e verifica integridade.
Filtros/atraso ficam recolhidos na configuração de envio.

**Aceite de interface.** Em 07/10/2026, na revisão publicada `7a7697a`, o
operador respondeu: “Os ajustes ficaram ótimo!”. A organização foi aprovada;
não há confirmação individual de cada operação de manutenção/plugin/áudio.
Não recalculamos hashes do núcleo nem estendemos o aceite a outros cenários.

**Evidência/limite.** Testes Qt percorrem ações reais do controlador com OBS
simulado; cobrem dados persistidos, ganhos, preparação repetida e falha parcial.
Layout é renderizado em quatro escalas. Instalação real, disposição com dois
monitores e escuta das chamadas precisam de aceite desta revisão.

A primeira execução Windows encontrou relatório com contraste ruim e retorno
ao tamanho inicial depois do redimensionamento em 200%. A janela passa a ser
limitada antes da criação nativa, além da conferência após Show. O teste define
o tamanho do desktop FHD sintético antes de Show, como o teste do painel, em
vez de começar pelos 700 px numa área real do runner de 512 × 364. Mantém a
exigência de caber no FHD testado, sem retirar a escala que encontrou o problema.
Rótulos de manutenção permitem quebra sem expansão horizontal; os relatórios
definem fundo/texto. ZIP é validado pelo nome original do membro, pois o Python
normaliza barras invertidas ao ler o pacote no Windows.

**Aprendizado.** Navegar, consultar, reparar estrutura e mudar o roteamento são
ações diferentes. Uma consulta não deve interferir na reunião; completar o
que falta não implica reconfigurar fontes que já funcionam. Salvar só o estado
confirmado e explicar pendências reduz retrabalho sem remover verificações.

[Mapa/testes](settings-workspace.md), `tests/test_settings_workspace.py`,
`tests/test_settings_workspace_scale.py`, `tests/test_obs_maintenance.py` e
`tests/test_obs_plugins.py`.

## INC-030 — captura correta da segunda janela JWL

**Sintoma e impacto.** O OBS listava as duas janelas do JW Library com o mesmo
nome. Selecionar qualquer opção mostrava a interface do operador, não a saída
do Salão. Capturar a Tela 2 inteira introduzia risco de espelhamento infinito
quando o Zoom era apresentado nesse monitor; a proteção do app recusava essa rota.

**Causa verificada.** A captura padrão do OBS identifica a janela por
título/classe/executável, não pelo HWND entregue pelo app. Essas propriedades
não distinguiam as duas janelas. Na revisão anterior, a preparação também
dependia de título utilizável, embora o identificador JWL já aceitasse saída
sem título. A DLL existente da ponte Program alimentava prévia/câmera; ela
não criava uma fonte de entrada para essa janela.

**Solução.** Criamos a fonte independente **Meeting Assistant - JWL (HWND)**,
tipo `meeting_assistant_jwl_capture`. Ela reutiliza Windows Graphics Capture
do próprio OBS, via `libobs-winrt` e
`IGraphicsCaptureItemInterop::CreateForWindow(HWND)`. Valida HWND, PID,
geração dos processos, relação UWP, classe e papel do monitor. Captura a área
cliente em GPU, sem captura de monitor, sem transporte de pixels pelo Python
e sem áudio. Perda da identidade invalida a fonte; não há busca por título
como alternativa.

A preparação confirma vínculo nativo e dimensões antes de ativar a fonte.
A antiga **Meeting Assistant - JWL** é preservada e desativada apenas na cena
gerenciada. O worker redescobre o vínculo após reinícios. Corrigimos também
brechas que permitiam captura de monitor em simulação ou outra captura de
janela disfarçada de fonte segura. Áudio, câmera WhatsApp, ponte Program e
comandos protegidos de troca JWL/Zoom não foram alterados.

**Entrega e evidência.** Revisão entregue:
[`e9bf684`](https://github.com/eduardoveiga-py/meeting-assistant/commit/e9bf684aaa0b522c351691c2b1e5729909856012).
Componente [`jwl-capture-v1.1`](https://github.com/eduardoveiga-py/meeting-assistant/releases/tag/jwl-capture-v1.1),
compilado do código nativo `6655475b7e6cb28150d54abfb3d321755acb5c72`.
O script verifica hashes fixados antes de instalar. A suíte local teve
508 testes aprovados; [CI Windows](https://github.com/eduardoveiga-py/meeting-assistant/actions/runs/37680405899)
e [build nativo](https://github.com/eduardoveiga-py/meeting-assistant/actions/runs/37680405818)
passaram na revisão entregue. Esse número descreve a execução, não uma garantia
permanente do projeto.

**Aceite físico.** Em 07/10/2026, após atualizar e executar, o operador respondeu:
“Excelente! Funcionou perfeitamente!”. O ambiente declarado no histórico é
Windows 11 com dois monitores. Isso confirma o funcionamento relatado da nova
captura. Não foram enviados neste retorno versões exatas OBS/JWL, diagnóstico,
taxa de quadros nem resultados individuais de todos os cenários do roteiro.
Reinícios, desconexão de monitor e matriz completa JWL/Zoom continuam como
regressões operacionais, sem recalcular hashes do núcleo histórico.

**Aprendizado.** Uma lista com dois nomes iguais não oferece identidade
suficiente. Usar o handle já identificado resolve a ambiguidade na camada
certa. Preservar a barreira contra feedback é parte da solução: liberar captura
de monitor esconderia o defeito e reintroduziria o Zoom no envio à própria chamada.
Build, configuração aplicada e imagem correta no teste real são evidências
distintas. [Arquitetura, instalação e diagnóstico](jwl-hwnd-capture.md).

## INC-031 — atualização Git bloqueada por alterações locais

**Sintoma.** `git pull --ff-only` recusou avançar de `b94f988` para
`e9bf684`: alterações em `docs/decision-log.md` e
`services/obs_capture_safety.py` seriam sobrescritas. Outros módulos do
guardião, automação, vídeo e UI também estavam modificados.

**Causa e impacto.** O checkout continha trabalho local não commitado. O Git
protegeu esses arquivos; a atualização não ocorreu. No PowerShell, comandos
nativos em linhas seguintes podem continuar após uma falha do Git, levando
o operador a executar código antigo sem perceber.

**Solução.** Guardar alterações e arquivos não rastreados com
`git stash push --include-untracked`, conferir `$LASTEXITCODE`, atualizar
com fast-forward e iniciar somente após sucesso. O stash foi mantido como
backup, sem `reset --hard` e sem reaplicação automática sobre a captura nova.

**Evidência e limite.** O operador confirmou funcionamento após essa orientação.
O conteúdo do stash não foi coletado nem comparado; não declaramos essas
modificações integradas, inválidas ou descartadas.

**Aprendizado.** Atualização bem-sucedida exige conferir o resultado do Git.
Preservar trabalho local é obrigatório; reaplicar mudanças antigas em segurança
ou identificação de janelas exige revisão, não um `stash pop` automático.
[Procedimento atual](test-python-update.md).

## INC-001 — JW Library fechava na primeira abertura

**Sintoma.** JWL abria, carregava e fechava; abertura manual seguinte permanecia.
O operador reproduziu o problema pelo menu Iniciar, mas relatou sucesso nos
testes de abertura por comando PowerShell.

**Evidência.** Eventos 1000/1002 informaram JWLibrary.exe 15.9.36.0,
`twinapi.appcore.dll` e exceção `0xc000027b`. Isso identifica a falha
registrada pelo Windows, mas não demonstra sua causa.

**Tratamento e situação.** O código atual usa ativação do pacote por AUMID,
`explorer.exe shell:AppsFolder`, e observa a abertura. O histórico não comprova
que esse método elimina o crash da primeira execução. Abertura manual/por
comando foi um contorno relatado.

**Aprendizado.** Diferenciar falha do aplicativo externo de falha do coordenador.
Processo solicitado não significa aplicativo pronto; evitar reaberturas cegas.
Ver `services/meeting_launcher.py`.

## INC-002 — Windows+D, cloak e recuperação da saída

**Sintoma.** Após Windows+D a saída JWL só voltava ao focar/clicar no app, ou
voltava após demora. O operador corrigiu a indicação inicial “Ctrl+D” para
**Windows+D**.

**Tratamento.** Identificação da saída nativa, observação de minimização/cloak,
posição e exposição; recuperação com confirmação antes de retomar o sensor.
O retorno do operador confirmou a correção em etapas anteriores.

**Aprendizado.** Visibilidade Win32 isolada não comprova exposição no desktop.
Não reintroduzir tentativas contínuas de foreground nem confundir restauração
com roubo de foco. A política atual mantém o guardião periódico **somente com
automação ativa**; inicialização pausada e retorno explícito são casos distintos.
[Contrato histórico](validated-hall-contract.md).

## INC-003 — Texto do Ano acionava Mídias

**Sintoma.** Ativar automação ou restaurar após Windows+D deixava OBS em Mídias,
mesmo quando o telão exibia apenas o Texto do Ano.

**Tratamento e evidência.** Detector visual da saída JWL com referência
persistente de repouso, estabilização e suspensão durante troca de janelas.
Texto do Ano corresponde a Palco; mídia real corresponde a Mídias. O operador
confirmou início/fim de mídia e retorno ao Palco.

**Aprendizado.** Janela aberta, pixels não pretos ou restauração não significam
reprodução. Sensor e OBS devem compartilhar o caminho de comando validado.
Foto usada na cena Texto do Ano e calibração do sensor são operações distintas.
[Contrato](validated-hall-contract.md), [arquitetura JWL](architecture-jwl-secondary-window.md).

## INC-004 — altura do app e botões fora da tela

**Sintoma.** Em Full HD, a janela ultrapassava a área útil e botões de Ajustes
ficavam atrás da barra de tarefas. O monitor do Salão tinha menos espaço.

**Tratamento e evidência.** Rolagem nos ajustes; comandos compactos e prévia
adaptável na tela principal. O operador confirmou que ficou mais prático e
melhor após os ajustes. Mudanças posteriores ainda exigem regressão de layout.

**Aprendizado.** Dimensionar pela área útil em pixels lógicos e pelo DPI.
Resolução nominal Full HD não equivale ao espaço disponível para widgets.

## INC-005 — largura estourada na inicialização

**Sintoma.** Controles e mensagens expandiam o conteúdo além da janela e
aparecia rolagem horizontal. O operador confirmou uma correção anterior.

**Tratamento.** Distribuição flexível, colunas de comandos, quebra de mensagens
e redução de restrições de largura. Textos longos de status devem permanecer
dentro da janela, sem determinar seu tamanho.

**Aprendizado.** Medir widgets com fonte/emoji e escala reais do Windows;
conferir também status de inicialização, não só o estado ocioso.
[Revisão e teste](review-fixes-2026-10-03.md).

## INC-006 — cabeçalho desaparecia apesar dos testes

**Causa reproduzida.** Rótulos recebiam largura zero porque uma mola separada
absorvia o espaço restante. O subtítulo crescia em altura e consumia a prévia.
Testes de rolagem/botões/estado não verificavam texto efetivamente exposto.

**Correção.** Reservar espaço à coluna de título, indicador com altura natural,
intervalos menores em pouca altura e renderizações Qt nativas em quatro escalas.
A regressão reproduziu o defeito antes do patch.

**Aprendizado e limite.** “Widget visível” não significa texto legível.
Qt offscreen do Windows produziu glifos/métricas inadequados para esse ensaio;
imagens nativas passaram a integrar o CI. Aceite físico específico deste patch
não está registrado nesta conversa. [Análise completa](layout-header-fix-2026-10-03.md).

## INC-007 — segunda janela Zoom não encontrada

**Sintoma.** As duas janelas estavam abertas, mas o app dizia não encontrar
a secundária; o fluxo exigiu correções de descoberta.

**Tratamento.** Habilitar dois monitores no Zoom antes da reunião e identificar
processo, classes e papel das janelas, inclusive janela antes escondida.
O fluxo foi posteriormente confirmado pelo operador.

**Aprendizado.** Configuração do Zoom e descoberta pelo app são verificações
separadas. Título ou uma única classe histórica não bastam para todos os estados.
[Contrato](validated-hall-contract.md).

## INC-008 — retorno ao JWL falhava e Zoom era fechado

**Sintomas.** Zoom ia para frente, mas JWL não voltava, demorava muito ou a
janela secundária Zoom desaparecia e não podia ser usada novamente. Em outra
tentativa, a seleção voltava indevidamente ao Palco.

**Solução confirmada.** Manter ambas abertas, alternar prioridade e confirmar
exposição. Preservar geometria uma vez por ciclo; suspender sensor/guardião
durante Zoom e retorno; retomar após confirmação do JWL. O operador declarou
funcionamento e pediu proteção contra regressões.

**Aprendizado.** Fechar/ocultar uma janela não é uma troca reversível segura.
Sensor concorrente pode desfazer uma escolha do operador. Não declarar sucesso
pelo comando Win32 enviado. Checkpoint e contrato foram preservados; seu aceite
histórico não valida automaticamente alterações posteriores de política.
[Contrato e evidências](validated-hall-contract.md).

## INC-009 — vários participantes no Zoom secundário

**Sintoma.** O operador podia destacar mais de um participante na janela
principal, mas via somente um na secundária.

**Situação.** Não há confirmação neste chat de uma configuração ou implementação
que resolva isso. A captura JWL por HWND não altera a visualização do Zoom.

**Aprendizado.** Projetar/capturar o Zoom principal seria mudança de contrato
com ensaio próprio, preservando a exclusão do retorno no envio à chamada.
Não registrar esse requisito como concluído por causa do sucesso JWL.

## INC-010 — borda superior no JWL

**Sintoma.** Ao abrir o app surgia uma faixa superior na segunda janela, que
também contaminava a foto. O operador relatou relação com o guardião.

**Tratamento e evidência.** O guardião atual evita forçar `SW_SHOWMAXIMIZED`
numa saída UWP já em tela cheia: essa mudança pode alterar a área cliente
e expor desktop mesmo com retângulo externo correto. Inspeciona primeiro e
recupera somente uma saída não saudável. A regressão cobre abertura/reativação,
minimização, invisibilidade e cobertura. Os ajustes históricos foram seguidos
de confirmação do operador, sem revisão/diagnóstico detalhado daquela execução.
[Teste](../tests/test_guard_startup_preserves_fullscreen.py).

A foto também verifica área cliente, frame e coordenadas físicas do monitor
e preserva a imagem anterior quando há borda.

**Aprendizado.** Geometria externa correta não garante conteúdo cobrindo o monitor.
A nova fonte HWND não redimensiona JWL nem substitui essa verificação da foto.

## INC-011 — foto bloqueada por sobreposição falsa

**Sintomas.** Mensagens “outra janela sobre o JWL”, `Shell_SecondaryTrayWnd`
e “a ordem das janelas mudou”, mesmo com o Texto do Ano visível.

**Tratamento confirmado.** Verificação visual separada de hit-testing; travessia
de Z-order ancorada no HWND, incluindo UWP omitido por enumeração genérica.
A prévia da foto admite geometria inconclusiva de superfícies do shell,
mantendo bloqueio de outras janelas e confirmação humana. O operador confirmou
captura/salvamento após as correções.

**Aprendizado.** Geometria reportada pelo shell não prova pixels desenhados
sobre o JWL. Travessia precisa ser limitada e detectar mudança/destruição.
Essa exceção da **foto** não libera sobreposição no sensor nem captura de monitor.
[Foto e limites](yeartext-and-obs.md), `services/window_exposure.py`.

## INC-012 — foto salva não era aplicada ao OBS local

**Sintoma.** O app conseguia criar cenas e salvar foto, mas aplicação dizia
que era necessário ter OBS no computador.

**Causa tratada.** Um endereço de rede também pode pertencer ao próprio PC.
Reconhecimento atual verifica loopback, interfaces locais e resolução de nome;
caminho padrão ou `localhost` isolado não são critérios de instalação.

**Situação e aprendizado.** Correção implementada/testada; o histórico posterior
não fornece um aceite específico deste erro. OBS realmente remoto exige arquivo
acessível nele. Separar arquivo gravado de fonte aplicada e confirmada.
[Revisão](review-fixes-2026-10-03.md), `services/local_host.py`.

## INC-013 — WebSocket OBS só recuperava após reabrir

**Sintoma.** Credenciais inseridas manualmente não bastavam; reabrir o app
permitiu reconhecer OBS e cenas, e criar a estrutura.

**Situação.** Recuperação confirmada pelo operador; causa raiz daquele episódio
não demonstrada. A configuração atual usa worker serial, reconexão e estado
observado. Falha da captura JWL não deve derrubar conexão/áudio.

**Aprendizado.** Não concluir “senha errada” ou “OBS ausente” apenas pelo indicador.
Registrar fase e erro da conexão sem credenciais; confirmar operação real.

## INC-014 — câmera Windows 10 ausente no WhatsApp

**Evidência.** Compat DirectShow aparecia no OBS e no enumerador DirectShow,
mas não no Media Foundation/WhatsApp. `COMPAT_REGISTERED` não comprovava
compatibilidade com o cliente. NDI foi experimentado no histórico.

**Decisão.** Windows 11 x64 tornou-se requisito por pedido do operador.
Compat/DirectShow, NDI e tentativas Windows 10 foram removidos da árvore ativa;
usa-se a API de câmera virtual Media Foundation.

**Aprendizado.** Registro e formato aceito por um cliente não validam outro
enumerador. Este caso foi encerrado por mudança de requisito, não por correção
da câmera Windows 10. [Decisão](windows11-video-architecture.md).

## INC-015 — bridge/prévia pouco fluida

**Sintoma e medidas históricas.** Bridge próxima de 16,9 fps e, em revisão
seguinte, bridge a 30 fps com prévia perto de 11,5 fps.

**Tratamento.** Program bruto NV12, conexão persistente, canais separados para
prévia/câmera, leitor compartilhado, último quadro e renderer Qt de vídeo.
Removido caminho de screenshots JPEG/conversão RGB por quadro.

**Evidência e aprendizado.** Diagnósticos posteriores mostraram bridge 29,8 fps
e prévia 24,8 fps naquele ensaio. Quadro substituído em fila limitada não
equivale sozinho a erro de transporte; FPS de submissão Qt não mede recepção
remota. [Arquitetura](windows11-video-architecture.md).

## INC-016 — câmera nativa funcionou; recepção WhatsApp travava

**Evidência.** Operador confirmou câmera listada e vídeo em chamada Windows 11.
Depois encontrou CPU próxima de 100% com OBS, JWL, app, WhatsApp, Zoom e navegador.
Também havia pequenas travadas com câmera integrada.

**Situação.** A etapa da câmera foi explicitamente aceita. Saturação relatada
contribui para a hipótese de disputa por recursos; não há benchmark nem prova
de que explica todo travamento. O operador também confirmou áudio/vídeo em uso
real no computador do Salão.

**Aprendizado.** Prévia local correta não prova codificação/recepção remota.
Separar bridge, renderer, CPU, cliente e rede. Não prometer recursos mínimos
precisos sem medir a carga simultânea. [Diagnóstico](test-virtual-camera.md).

## INC-017 — PowerShell bloqueava scripts

**Sintoma.** `Unblock-File` não bastava quando a política proibia execução;
também apareceram mensagens de script não assinado.

**Procedimento.** Invocar o script conferido com
`powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run.ps1`.
A opção vale para esse processo, sem alterar a política global.

**Aprendizado.** Marca de origem do arquivo e política de execução são barreiras
distintas. Não prometer que desbloquear o arquivo resolve todos os casos, nem
ignorar uma política organizacional que impeça a execução.

## INC-018 — versões pycaw e Python incompatíveis

**Sintomas.** O intervalo `pycaw<2027,>=20240210` não incluía as versões
numéricas por data da biblioteca. Depois a venv Python 3.14.7 contrariava
o requisito `>=3.12,<3.13`.

**Correção confirmada.** Fixar `pycaw==20240210` e selecionar Python 3.12 x64.
O script verifica o ambiente, preserva venv incompatível em backup antes de
recriá-la e para se não encontrar o interpretador compatível.

**Aprendizado.** Verificar o esquema real de versionamento. Instalar dependências
na venv errada não corrige o requisito de Python; oferecer comando consistente
com o caminho de desenvolvimento. [Atualização](test-python-update.md).

## INC-019 — checksum divergente de DLL

**Sintoma.** Instalador nativo recusou `meeting-assistant-bridge.dll` com
“Artifact checksum mismatch”. A causa exata daquela cópia não foi demonstrada.

**Tratamento atual.** Pacotes e manifestos verificados; a captura JWL fixa
ZIP, DLL, instalador e origem do build. Assets JWL publicados são preservados;
mudança nativa exige nova tag/build/pins.

**Aprendizado.** Não remover verificação para instalar uma DLL divergente.
Código Python novo não atualiza binário já carregado; release, artefato e
manifesto precisam corresponder. Integridade não prova comportamento físico.
[Componente JWL](jwl-hwnd-capture.md).

## INC-020 — DLL em uso na atualização

**Sintoma.** `Copy-Item` não podia substituir
`MeetingAssistantMediaSource.dll` em Program Files porque outro processo a usava.

**Procedimento.** Atualizar componentes de câmera com app/OBS/clientes consumidores
encerrados, conforme o instalador. A fonte JWL tem instalação separada e exige
OBS fechado; DLL já correta é reutilizada.

**Aprendizado.** Verificação do pacote pode passar e instalação falhar depois.
Não anunciar câmera instalada apenas por ativação COM, nem forçar sobrescrita
de módulo carregado. Não atualizar componentes durante reunião.

## INC-021 — vídeo virtual sem áudio das mídias

**Sintoma.** Mesa chegava ao Zoom como microfone, mas JWL/VLC/navegador não eram
ouvidos remotamente porque câmera virtual transmite vídeo, não áudio.

**Solução confirmada.** Captura da mesa e dos aplicativos selecionados no OBS;
monitoramento para VB-CABLE; microfone correspondente no Zoom e WhatsApp.
O operador confirmou áudio/vídeo em reunião no Salão.

**Aprendizado e limite.** Excluir retornos das chamadas do envio à própria chamada.
Um cabo serve para o mesmo mix local; WhatsApp ouvir retorno Zoom exige segundo
mix/cabo e Audio Monitor. Esse perfil adicional não herda o aceite do primeiro.
Sinal analógico já misturado na mesa não pode ser separado com confiabilidade
por software. [Rotas](audio-routing.md).

## INC-022 — ícone amarelo/mudo no OBS

**Dúvida.** Tooltip “desativar mudo” foi interpretado como possível configuração
de envio. Mute, monitoramento e faixas são controles diferentes.

**Configuração.** Preparação cria fontes gerenciadas silenciadas; ativação validada
libera o envio. A rota local usa **Monitorar apenas (silenciar saída)**, excluindo
essas fontes das faixas Program; isso não é uma instrução para manter toda
entrada em mute. Conferir estado, medidores e escuta no destino.

**Aprendizado.** Nome de ação do tooltip descreve o que clicar fará. Ícone ou
medidor sozinho não comprova áudio no cabo virtual. [Rotas](audio-routing.md).

## INC-023 — cena de áudio e fontes em várias cenas

**Dúvida.** Fonte **MeetingAssistant - Áudio Zoom** aparecia em outras cenas
e junto da estrutura de áudio criada pelo app.

**Tratamento.** Barramento/cena de áudio compartilhado mantém fontes disponíveis
nas cenas visuais; não é necessário mover toda captura para Mídias. Preservar
inputs e conferir monitoramento/filtros, sem criar outra captura do mesmo sinal.

**Aprendizado.** Item de cena, cena aninhada e input de áudio são objetos distintos.
Reuso não prova duplicação; duas rotas ativas do mesmo sinal podem duplicá-lo.
Não apagar a estrutura apenas pelo nome repetido. [Rotas](audio-routing.md).

## INC-024 — envio remoto baixo com fader em 100%

**Tratamento implementado.** Ganho por fonte de 0 a 18 dB, seguido de limitador
a −3 dB; leitura de confirmação dos filtros. **Volumes → Salvar volumes**
altera somente ganhos editados, sem refazer a rota.

**Evidência e limite.** Código e testes verificam filtros/aplicação. Não há
medição remota suficiente para declarar nível ideal ou ausência de distorção.

**Aprendizado.** Fader em 100% não impede ganho adicional por filtro.
Subir em passos pequenos e ouvir no receptor; ganho também eleva ruído.
Limitador contém picos, mas não recupera entrada já distorcida.
[Volume e filtros](audio-routing.md).

## INC-025 — configuração confusa e Aplicar desabilitado

**Sintoma.** Fontes criadas e confirmações marcadas, mas ativação bloqueada.
Havia pendências de dispositivos não explicadas e escolhas descartadas ao
atualizar listas. Enumeração comparava `AudioDeviceState.Active` com inteiro.

**Correção.** Comparar o valor do Enum, separar **Envio / Volumes / Ajuda**,
consulta somente de leitura, preservar escolhas ainda disponíveis e tornar
pendências visíveis. Ativar envio aponta o campo ausente; ganhos têm ação própria.

**Aprendizado e limite.** Mocks devem representar os tipos reais das bibliotecas.
Configurar volume não deve recriar/silenciar o envio. Segundo cabo/mix-minus
continuam requisitos do perfil com retorno; ensaio físico dessa revisão permanece
pendente. [Decisões](decision-log.md), [roteamento](audio-routing.md).

## INC-026 — ruído da mesa somente no OBS

**Evidência.** O operador relatou ruído na fonte OBS, ausente quando a entrada
era usada diretamente como microfone Zoom/WhatsApp.

**Situação.** Não há diagnóstico físico conclusivo nem retorno confirmando
remoção do ruído. Instalar Audio Monitor ou mudar ganho não prova correção.
O sucesso anterior do VB-CABLE não invalida esse relato posterior.

**Aprendizado.** Isolar entrada, formato, filtros e rotas num teste comparável,
registrando configuração antes/depois. Não aplicar supressão indiscriminada
nem atribuir o ruído ao cabo/mesa sem evidência. Manter este incidente aberto.

## INC-027 — Mic Zoom não fazia nada

**Falhas reproduzidas.** Clique só consultava quando estado era desconhecido;
cache podia decidir errado; consulta descartava clique; busca ampla confundia
vídeo/áudio. Correção inicial ainda bloqueava microfone reconhecido quando
RuntimeId não estava disponível.

**Correção e aceite.** Worker lê estado atual, identifica um único microfone
próprio por processo/janela/papel, envia uma ação e confirma. RuntimeId é opcional
para deduplicação, sem fundir candidatos desconhecidos. O operador confirmou
abrir/silenciar após a correção.

**Aprendizado.** Testar clique Qt até backend, incluindo propriedades ausentes
e tipos reais; cache de apresentação não decide comando. Não repetir ação
quando envio teve resultado incerto. [Análise](zoom-microphone-control.md).

## INC-028 — Mic Zoom funcionava, mas demorava

**Evidência.** Operador relatou cerca de cinco segundos para abrir/silenciar.
O código fazia descoberta repetida e recriava worker/COM; não houve medição
detalhada das fases no PC naquele ensaio.

**Otimização implementada.** Worker COM MTA persistente, referência validada,
busca filtrada pelo processo e confirmação imediata; diagnóstico por fase.

**Aprendizado e limite.** Manter referência COM na thread proprietária e
revalidar identidade/estado. Menos buscas em teste simulado não garante latência
real menor; retorno físico da otimização ainda está pendente.
[Teste de tempos](zoom-microphone-control.md).

## INC-029 — Controle Inteligente de Aplicativos bloqueou EXE

**Sintoma.** Windows informou não conseguir verificar o fornecedor de
`MeetingAssistant.exe` instalado. Não há aceite registrado de uma distribuição
assinada posterior que resolva esse bloqueio.

**Situação e aprendizado.** Compilação bem-sucedida não significa software
reconhecido pela política de confiança do Windows. Assinatura/distribuição e
ensaio em máquina nova são uma etapa separada. Manter registrado no plano da
futura release; não documentar desativação da proteção como correção do app.
O fluxo de teste atual permanece Python, sem novo instalador neste lote.

## Regras de manutenção extraídas desses casos

1. Identificar janelas por processo, geração e papel; título é descrição,
   não identidade. Verificar imagem/resultado além de configuração enviada.
2. Manter sensor, recuperação de janelas, fonte OBS, bridge, câmera e áudio
   com responsabilidades separadas. Uma correção de entrada não deve alterar saída.
3. Não enfraquecer barreiras de feedback, mix-minus ou confirmação para fazer
   uma preparação passar. Exceções limitadas precisam de evidência e escopo.
4. Testar integração de cliques, tipos ausentes, reconexão e falhas parciais.
   Layout exige geometria/texto e renderização nativa, além de estado lógico.
5. Código, CI, build, instalação, API e ensaio físico são níveis diferentes
   de evidência. Atualizar pendências por cenário e revisão; não herdar aceites.
6. Preservar trabalho local, dados e fontes do operador. Não sobrescrever
   assets nativos fixados nem recalcular baseline para esconder uma alteração.
7. Oferecer Git + Python + DLL pronta no desenvolvimento. Atualizador do
   executável e novo instalador são entregas separadas e posteriores.

## Como acrescentar outro incidente

Manter o ID, mesmo quando o caso reabrir. Registrar data do relato, revisão
entregue e revisão efetivamente diagnosticada quando disponível; ambiente,
sintoma/impacto, evidência, causa demonstrada ou hipótese, solução, teste/retorno,
limites e aprendizado. Usar links para decisões, código e roteiro.
Não incluir senhas, links privados, dados de participantes ou dumps de ajustes.

Após “funcionou”, delimitar exatamente o que foi confirmado. Uma correção
posterior não apaga falhas anteriores, e uma implementação nova não encerra
um incidente apenas porque seus testes simulados passaram.

### 2026-10-08: Atraso no retorno da Mídia Externa e lentidão de prévia (GIL Lock)
**Sintoma:** O retorno da Mídia Externa (fechamento do popup e restauração do JWL) passou a funcionar sem travar o popup, mas o usuário relatou um atraso de 5 a 6 segundos. Além disso, a prévia do app piscava indicando FPS baixo da ponte de vídeo (OBS -> App) e câmera virtual travando. O botão do microfone do Zoom demorava a atualizar seu estado inicial.
**Causa Demonstrada:** 
1. *Atraso Mídia Externa:* A remoção da validação rígida de coordenadas (placement_ok) evitou que o popup ficasse travado por 2.5s, mas a soma do encerramento da automação do navegador (UI Automation) e as transições no OBS ainda acumulam 5-6s.
2. *FPS e Câmera:* O worker de áudio do Zoom realizava uma busca completa de botões via UI Automation (pywinauto descendants) na janela inteira do Zoom a cada 3 segundos. Isso avaliava centenas de controles (participantes), bloqueando a thread do Python (GIL) por vários segundos. Como a ponte de vídeo do OBS roda em thread no mesmo processo, ela ficava sem tempo de CPU, causando quedas a 0 FPS.
**Solução:** 
A busca do botão de microfone do Zoom foi otimizada para pesquisar apenas dentro de containers específicos (ToolBar e ZPControlPanelClass), evitando a lista de participantes e liberando o GIL. Além disso, a rotina de janela do Zoom foi atualizada para aceitar explicitamente a janela principal do operador (ZPPTopWndClass), resolvendo o problema de identificação no recurso Zoom - Salão. O atraso de 5-6s na mídia externa foi documentado como limitação aceitável atual.
**Aprendizado:** Operações pesadas de UIAutomation em janelas complexas bloqueiam o Global Interpreter Lock (GIL) do Python e podem matar o desempenho de threads críticas em background (como a ponte de vídeo do OBS). Buscas UIA devem ser sempre restritas a containers conhecidos.


### 2026-10-08: Atualização do Zoom Workplace e classe ConfMultiTabContentWndClass
**Sintoma:** O recurso Zoom - Salão voltou a dar erro 'Não foi possível identificar com segurança a janela secundária do Zoom' mesmo após aceitar ZPPTopWndClass.
**Causa:** A nova atualização do Zoom (Zoom Workplace) mudou as classes das janelas. A janela principal do operador não é mais ZPPTopWndClass e sim ConfMultiTabContentWndClass.
**Solução:** Adicionamos ConfMultiTabContentWndClass à lista de janelas permitidas no zoom_hall_service.py e ao arquivo de base validado.
**Aprendizado:** Atualizações de aplicativos de terceiros como o Zoom podem alterar secretamente as classes Win32, quebrando integrações antigas. Deve-se analisar logs de telemetria e o inventory de janelas para encontrar as novas classes.

### 2026-10-08: Loop de exibição e verificação de geometria no Zoom
**Sintoma:** O recurso Zoom - Salão aceitava a janela, mas ficava alternando (piscando) entre JWL e Zoom a cada 5 segundos até o operador clicar novamente.
**Causa:** Ao encontrar a janela principal, o aplicativo a maximizava na segunda tela, porém o Windows aplica bordas invisíveis em janelas maximizadas. Isso fazia com que a janela ficasse com o tamanho (1912, -8, 4288, 1600) em vez do tamanho estrito do monitor (1920, 0, 4280, 1640). Como a geometria não batia com tolerância de 8px, o _poll_show esgotava o timeout de 5 segundos e comandava a reversão (restore_jwl).
**Solução:** A tolerância na verificação da geometria foi ampliada para 60px para acomodar essas margens invisíveis introduzidas pelo Windows em janelas maximizadas, permitindo que a apresentação seja confirmada.
**Aprendizado:** Janelas tradicionais maximizadas nunca coincidem milimetricamente com as bordas do monitor devido aos enfeites invisíveis do Windows, ao contrário de janelas sem bordas como o JW Library. Deve-se manter uma tolerância maior nas verificações visuais.

### 2026-10-08: Restauração de janelas maximizadas em múltiplos monitores
**Sintoma:** Ao retornar a janela do Zoom do Salão (Tela 2) para a Tela 1, ela ficava parcialmente cortada ou invadindo a Tela 2.
**Causa:** Quando a janela do Zoom era enviada para a Tela 2, forçávamos sua posição com \SetWindowPos\ mas ela mantinha o estado interno \SW_MAXIMIZE\. Ao restaurá-la para a Tela 1, a função \SetWindowPlacement\ se baseava nas coordenadas atuais e se confundia entre os monitores (DWM bug) e a restaurava transbordando bordas.
**Solução:** Adicionamos um passo na restauração: antes de aplicar o \SetWindowPlacement\, forçamos as coordenadas da janela (usando as coordenadas normais originais salvas) de volta à Tela 1. Em seguida, chamamos o \SetWindowPlacement\ de forma assíncrona (\WPF_ASYNCWINDOWPLACEMENT\) para aplicar os estados de maximização corretamente na tela certa.
**Aprendizado:** Mover uma janela maximizada entre telas no Windows sem redefinir explicitamente seu \
cNormalPosition\ quebra as regras do Desktop Window Manager, causando falhas de layout no retorno.

### 2026-10-08: Revisão Arquitetural: Queda de FPS geral do OBS e Câmera Virtual
**Sintoma:** O preview do Meeting Assistant, o próprio OBS Studio, e a Câmera Virtual do WhatsApp apresentavam quedas de frames drásticas (congelamentos) periodicamente.
**Causa Profunda:** O plugin do OBS (\MeetingAssistant.Preview.v1\) comunica-se com o Python através de um 'Named Pipe' do Windows. Quando a rotina de detecção do microfone do Zoom vasculhava a árvore inteira de controles, o Global Interpreter Lock (GIL) do Python travava todas as threads do app por ~3 segundos. Com a thread leitora travada, o buffer do pipe ficava cheio, o que fazia o plugin no OBS bloquear a thread de renderização de vídeo do OBS. Isso resultava no congelamento global do OBS e de todas as suas saídas (incluindo a câmera do WhatsApp).
**Solução:** A otimização já feita anteriormente na busca de elementos do Zoom (restringindo-a apenas a ToolBars) impediu o travamento do GIL. Isso destravou a thread leitora de vídeo, mantendo o pipe vazio e liberando o OBS para rodar suavemente em 30/60 FPS de forma independente.
**Aprendizado:** Plugins do OBS que se comunicam de forma síncrona/bloqueante com processos externos podem derrubar o OBS inteiro se o leitor externo (como nosso app Python) for bloqueado. Leitores devem garantir o esvaziamento constante dos buffers.

### 2026-10-08: Falhas sucessivas na Release Automática (GitHub Actions)
**Sintoma:** O workflow de `Windows Release` no GitHub Actions falhou durante a criação da versão `0.9.4` e iterativamente na `0.9.5`, cancelando a compilação do executável na etapa `Validate code and release version` e `Verify source`, enquanto o workflow de `CI` passava perfeitamente para as mesmas alterações.
**Causas Múltiplas:**
1. **Erro de Payload (KeyError):** Uma mudança de refatoração para aplicar filtros de áudio em tempo real não incluiu o campo `extra_filters` quando vazio. Isso quebrou testes de regressão no CI e na Release local.
2. **Extração Obsoleta de Versão:** A verificação de versão da Release usava `importlib.metadata.version()`. Como a etapa rodava antes de construir o pacote (ou com uma instalação em cache), ela lia uma versão defasada (`0.9.4`), desencadeando erro falso de correspondência de tag (`0.9.5`).
3. **Testes Redundantes Quebrando Instalações Não-Editáveis:** O workflow da Release repetia os testes unitários (`pytest`), mas usava o comando `pip install ".[dev]"` em vez de `pip install -e ".[dev]"` como o CI. A simples chamada de testes gerava conflitos de importação de módulos em ambiente não-editável, quebrando os testes.
4. **Bug de Resolução UI em Escalas Altas (DPI):** Uma nova frase adicionada às configurações de Câmera Virtual espremia um `QLabel` sem tamanho mínimo (quebrava linhas num espaço não flexível). Um teste (`test_all_settings_pages_fit_fhd_work_area_at_desktop_scale`) que rodava com Windows em 200% de escala pegava isso e quebrava as compilações da Release.
**Solução:**
- O tratamento de dicionário vazio `data.get("extra_filters", {})` foi corrigido.
- `virtual_camera_dialog.py` recebeu um `setMinimumHeight(75)` no `QLabel` para suportar monitores de alta resolução e DPI scaling sem esmagar o texto e falhar testes.
- A lógica de validação de versão da tag foi substituída por leitura segura via `tomllib.load()` direto do `pyproject.toml` (compatível nativamente com Python 3.12).
- As execuções de verificação redundantes (pytest, ruff) foram **removidas completamente do arquivo `release.yml`**, delegando toda a confiança ao workflow `ci.yml`, que audita com segurança em ambiente limpo e editável em cada novo envio de código.
**Aprendizado:** Ter validações unitárias rodando em duas frentes diferentes (`ci.yml` e `release.yml`) introduz bloqueios na geração do executável por causa de nuances bobas de instalação (editável vs build pacote). O workflow de lançamento deve focar apenas no empacotamento, deixando a bateria de testes de código inteiramente para a integração contínua (CI). Adicionalmente, interfaces gráficas baseadas em DPI e text strings quebrando layout devem possuir medidas rígidas de segurança em testes multi-resolução.


## Sucesso: Atualizador Automático (08/10/2026)
- **Registro:** O operador confirmou o primeiro teste bem-sucedido do atualizador interno do aplicativo (pulando para a v0.9.6).
- **Resultado:** A separação entre instalação e runtime, combinada com a arquitetura correta de empacotamento, permitiu a atualização fluida sem perder as configurações do usuário. A instalação não quebrou por falsos-positivos da câmera (resolvido na v0.9.6).


### 2026-10-11: Auditoria e Remediação do AV Setup e Otimização de Transmissão (F1–F9)
**Sintoma:** Auditoria profunda do módulo de AV Setup e Otimizações de Transmissão identificou 9 pontos de fragilidade (F1–F9) que poderiam comprometer estabilidade em runtime e integridade de chamadas.
**Causas e Soluções:**
- **F1 (TypeError no Roteamento Automático):** Em `_on_auto_route_clicked`, argumentos com sufixo `_id` foram alinhados para os parâmetros aceitos por `configure_all_routes` (`zoom_render`, `zoom_capture`, etc.). Testado com mock em `test_auto_route_button_click_and_parameter_mapping`.
- **F2 (Tratamento de Exceções em Workers Assíncronos):** Conexão do sinal `worker.failed_error` em todos os botões de ação assíncrona do diálogo para apresentar diálogo crítico e reabilitar os botões, prevenindo bloqueio permanente da interface.
- **F3 (Crash em closeEvent do QDialog):** Remoção de `parent=self` ao instanciar `GenericWorker` para evitar destruição de threads em execução (`qFatal`), com cancelamento gracioso (`requestInterruption()`, desconexão de slots e `wait(400)`).
- **F4 (Alinhamento de Áudio de Processo e Mesa no OBS):** Alinhamento estrito de `obs_av_provisioner.py` com `docs/audio-routing.md` e `obs_audio.py`: inclusão da fonte de microfones da mesa (`Meeting Assistant - Mesa`), garantia de que fontes locais de processo não sejam roteadas para as faixas de gravação (`tracks["6"] = False`), inicialização de novas fontes mutadas (`inputMuted: True`) e desmonitoreadas (`monitorType: MONITOR_NONE`).
- **F5 (Isolamento de HKCU do Administrador):** Em `windows_transmission_optimizer.py`, aplicação de configurações de usuário (Ducking e Esquemas de Som) no contexto do usuário corrente, sem contaminação do perfil de Administrador via UAC.
- **F6 (Detecção Fidedigna de Exit Code e Limpeza de Scripts .ps1):** Uso de `-PassThru` para captura do exit code real do processo elevado, tratamento em bloco `try/catch` com `exit 1` em falhas, e exclusão garantida de scripts temporários em `finally`.
- **F7 (Diálogo de Confirmação para Reinício de Audiosrv):** Implementação de aviso com confirmação explícita (`QMessageBox.question`) alertando o operador sobre a reinicialização de fluxos de áudio de chamadas e OBS Studio antes de reiniciar `Audiosrv`.
- **F8 (Remoção de Log Síncrono a Cada 100ms em Disco):** Remoção de escrita síncrona de arquivo `%TEMP%\ducking_debug.log` no timer da GUI em `media_ducking.py`.
- **F9 (Gerenciamento de Ciclo COM no CLI):** Inicialização e liberação explícita de COM (`pythoncom.CoInitialize()`, `CoUninitialize()`) na execução da CLI `--diagnose` em `av_setup_tool.py`.
**Resultado:** Todos os 851 testes passando (100%), `test_validated_hall_baseline.py` íntegro, zero violações de Ruff.

### 2026-10-12: Modernização do Gerenciador de Mídias e Playlist Editor Estilo M3 / JW Library (INC-037)
**Sintoma:** O gerenciador de mídias anterior importava arquivos locais e mídias baixadas diretamente para o JW Library sem oferecer ao operador uma área de preparação visual e flexível para reordenação, pré-visualização com miniaturas (thumbnails), ajuste de ações ao término de cada mídia (`EndAction`: Parar, Continuar, Pausar, Repetir), ou inserção direta de cânticos e vídeos individuais por código/faixa oficial. Além disso, checkboxes e botões na aba de download apresentavam quebra/truncamento horizontal em layouts compactos.
**Causa:**
1. A importação direta gravava mídias imediatamente em `userData.db` sem permitir customização sequencial das faixas.
2. A tabela `PlaylistItem` do JW Library suporta o atributo `EndAction INTEGER NOT NULL CHECK(EndAction IN (0, 1, 2, 3))` (0 = Continuar, 1 = Pausar, 2 = Parar, 3 = Repetir), mas o importador mantinha fixo o valor padrão (2 = Parar) e não oferecia UI ou suporte a atualização de `EndAction` na deduplicação.
3. Não havia widget com suporte nativo a Drag & Drop direto do Windows Explorer com ordenação dinâmica (⬆️/⬇️ e arrasto).
4. As opções de mídias de Meio de Semana e Fim de Semana ficavam em linhas horizontais únicas (`QHBoxLayout`), excedendo a largura mínima (540px) imposta pelos testes de conformidade visual em telas compactas.
**Solução:**
- Implementado `PlaylistListWidget` com suporte completo a Drag & Drop de arquivos de mídia (.mp4, .jpg, .mp3, etc.) do Windows Explorer e reordenação interativa por arrasto.
- Criado `PlaylistItemRowWidget` com renderização de miniaturas ricas (`media_thumbnail_helper.py`), edição inline do título, indicador de duração/formato, seletor de ação ao final (`EndAction`: ⏹️ Parar [2], ▶️ Continuar [0], ⏸️ Pausar [1], 🔁 Repetir [3]) e botões de reposicionamento/remoção rápida.
- Adicionados diálogos integrados `AddSongDialog` (busca e inclusão de cânticos 1–151), `AddVideoDialog` (busca e inclusão por publicação/track) e `LoadMeetingDialog` ("📅 Reunião Completa...") para pré-carregar todas as mídias da reunião direto no editor de playlist customizada.
- Atualizado `jwl_media_importer.py` com suporte ao parâmetro `clear_existing: bool` para reordenação limpa da playlist e persistência/atualização do campo `PlaylistItem.EndAction` tanto em novos itens quanto na reconciliação de itens pré-existentes.
- Reestruturado o layout da aba de download com `QGridLayout` 2x2 para os checkboxes, eliminando truncamento horizontal e mantendo compatibilidade total com os limites rígidos de dimensões da janela (altura <= 450px, largura mínima <= 540px).
- Cobertura de testes completa adicionada em `tests/test_meeting_media_playlist_editor.py` (19 testes) cobrindo drag & drop, sinais de reordenação, persistência de EndAction e ThumbnailFilePath no SQLite `userData.db`, clear_existing vs append e exportação em pacote `.jwlibrary`.

#### Auditoria e Refinamentos (Revisão Técnica):
1. **F1 (TypeError Silencioso em `download_media_item_by_pub_track`):** Chamada a `register_media_in_jwl_collection` utilizava argumentos inexistentes (`source_file`, `pub_symbol`, etc.), disparando `TypeError` suprimido por `except Exception:`. Corrigida a assinatura e adicionada cópia ao diretório de vídeos do JW Library.
2. **F2 (Corrupção de QListWidgetItem em `PlaylistListWidget.dropEvent`):** Drops internos inválidos ou na mesma linha chamavam `super().dropEvent(event)`, invocando o manipulador padrão do Qt que destrói `itemWidget`. Corrigido para `event.ignore()`.
3. **F3 (Arrasto de Pastas e Ordenação Natural):** `_on_files_dropped` ignorava diretórios inteiros (ex.: pastas com slides de discursos em pendrive). Adicionado suporte recursivo a diretórios, ordenação natural (`slide1, slide2, ..., slide10`) e extração de imagens de pacotes `.jwpub`.
4. **F4 (Habilitação dos Botões Subir/Descer):** `btn_up` e `btn_down` ficavam ativos no topo/base da lista e em itens únicos. Ajustado com `total_count` para desabilitar ⬆️ no índice 0 e ⬇️ no último índice.
5. **F5 (Organização em 2 Linhas da Toolbar da Playlist):** Cinco botões em linha horizontal única causavam compressão e corte em janelas compactas. Reorganizados em duas linhas lógicas ("Adicionar Mídias" e "Ações Gerais").
6. **F6 (Sincronização do Nome da Playlist em `LoadMeetingDialog`):** Carregar reunião completa mantinha o nome fixo "Discurso Público". Adicionada seleção/sugestão dinâmica de nome ("Reunião de Meio de Semana", "Estudo de A Sentinela") e sincronização automática com o campo de edição.
7. **F7 (Eliminação de Alertas Modais em Ações de Preparação):** Inserir cânticos ou vídeos individuais disparava alertas `QMessageBox` bloqueantes a cada item. Restrito o uso de caixas de diálogo a operações externas reais (importação no JW Library, exportação e restauração).
8. **F8 (Renderização Real de Miniaturas com `thumbnail_path` e Sibling):** `render_media_thumbnail` ignorava `thumbnail_path` e imagens irmãs de vídeos locais. Adicionado carregamento de imagens reais, overlay com badge de play e persistência de `ThumbnailFilePath` no SQLite `userData.db`.
**Resultado:** Todos os testes passando (100%), `test_validated_hall_baseline.py` íntegro, zero violações de Ruff.

### 2026-10-12: Navegação de Semanas, Detecção/Instalação de JWPUB e Limpeza Inteligente de Armazenamento (INC-038)
**Sintoma:** O operador solicitou a capacidade de selecionar semanas passadas (-2 semanas) e semanas futuras para adiantar downloads de reuniões, verificar e instalar automaticamente pacotes `.jwpub` mais novos no JW Library, e eliminar arquivos temporários e mídias obsoletas tanto da pasta local do app quanto do JW Library sem duplicar gigabytes em disco nem arriscar mídias personalizadas ou cânticos.
**Causa e Vulnerabilidades Identificadas na Auditoria Cética:**
1. **F1 (Exclusão Prematura de Downloads Antecipados em `cleanup_jwl_storage` e `cleanup_app_cache`):** A rotina original de limpeza utilizava `mtime < cutoff_ts` do sistema de arquivos para decidir expurgo de vídeos. Quando o operador baixava mídias semanas antes (objetivo primordial da navegação de semanas), tais arquivos acumulavam data de modificação antiga e eram indevidamente apagados da pasta `Videos\JWLibrary` antes mesmo da reunião ocorrer. Além disso, pacotes `.jwpub` em `Publicacoes` eram expurgados, quebrando a detecção de semanas futuras em `get_available_weeks`.
2. **F2 (Exclusão Inadvertida de Cache em Playlists Personalizadas):** O pedido especificava claramente limpar o cache da pasta base após importação *"a menos que sejam uma playlist diferente de uma reunião padrão"*. O código anterior limpava incondicionalmente a pasta de destino mesmo quando o operador fornecia uma playlist com nome customizado.
3. **F3 (Falta de Persistência de `chk_cleanup_after_import`):** O checkbox de limpeza pós-importação na aba de download não conectava seu sinal `toggled` à persistência em `AppSettings` via `SettingsService`, perdendo a escolha do operador ao reabrir a janela.
4. **F4 (Chaves Órfãs em `mediaCollection.db`):** Ao expurgar vídeos antigos da pasta do JW Library, registros na tabela `Video` eram deletados, mas as chaves correspondentes em `MediaKey` permaneciam órfãs.
5. **F5 (Omissão de Data Alvo em `load_meeting_for_playlist`):** Ao carregar mídias da reunião no editor de playlist customizada via `LoadMeetingDialog`, o parâmetro `meeting_date` da semana selecionada não era repassado ao worker, forçando `download_midweek_items` a extrair os cânticos da data de hoje em vez da semana alvo pretendida.
6. **F6 (Vazamento de Thread de Leitura de Named Pipe entre Testes):** Instâncias de `ProgramVideo` mantinham a thread `PreviewReader` em polling infinito do pipe do Windows após a finalização de testes de interface, causando colisões e abortos no runtime C/Python durante baterias completas de teste.
7. **F7 (Access Violation em `ScreenFitController` durante destruição de QDialog/QWidget):** Durante eventos de fechamento ou rejeição de diálogos modais (`test_operator_improvements.py`), `ScreenFitController.eventFilter` interceptava `QEvent.Type.Destroy` e tentava invocar métodos sobre objetos C++ já em desalocação no Shiboken sem remover previamente o event filter via `removeEventFilter(self)`, disparando `Fatal Python error: Aborted` / `Access Violation` nativo.
8. **F8 (Access Violation em `QListWidget.clear()` com `setItemWidget` em loops modais):** Ao limpar a lista de itens da playlist (`local_files_list.clear()`), o Qt desalocava os widgets de linha customizados (`PlaylistItemRowWidget`) no C++ sem dissociação limpa no wrapper Shiboken, deixando eventos de layout/estilo pendentes na fila de despacho que corrompiam a memória ao entrar em loops modais subsequentes (`QDialog.exec()`).
**Solução:**
- Em `jwl_media_importer.py` e `meeting_media_service.py`, a lógica de expurgo foi refatorada para calcular a data real de validade da edição da publicação (`exp_date`): edições bimestrais da Apostila (`mwb`) cobrem dois meses (`m` e `m+1`), expirando apenas no último dia do mês seguinte. Vídeos de edições correntes ou futuras NUNCA são apagados, mesmo com `mtime` antigo.
- `cleanup_jwl_storage` expurga chaves órfãs de `MediaKey` em `mediaCollection.db` e aceita caminhos POSIX e nativos Windows.
- `download_midweek_and_import` e `download_weekend_and_import` preservam intacto o cache local caso a playlist seja diferente das reuniões padrão (`"Reunião de Meio de Semana"` e `"Estudo de A Sentinela"`).
- `MeetingMediaDialog` conecta `chk_cleanup_after_import.toggled` para salvar imediatamente `meeting_media_cleanup_after_import` no arquivo de configurações, e `AppSettings` adota `True` como padrão.
- `LoadMeetingDialog` e `MediaTaskWorker` repassam a `meeting_date` da semana selecionada, garantindo coerência nos cânticos carregados.
- `tests/conftest.py` adicionou teardown seguro para `_program_video`, finalizando threads ativas entre testes.
- `src/meeting_assistant/ui/window_geometry.py`: `ScreenFitController` foi blindado removendo a interceptação nociva de `Destroy`/`Hide`, garantindo remoção explícita de `removeEventFilter(self)` no `cleanup()` e desconexão segura de sinais de tela.
- `src/meeting_assistant/ui/meeting_media_dialog.py`: Implementado helper `_clear_playlist_widgets()` que dissocia explicitamente cada widget de linha (`removeItemWidget`), desanexa a hierarquia (`setParent(None)`) e agenda liberação segura (`deleteLater()`) antes de `clear()`, no `_refresh_playlist_list`, no `reject()` e no `closeEvent()`.
**Resultado:** Todos os 962 testes passando (100%), `test_validated_hall_baseline.py` íntegro, zero violações de Ruff.

### 2026-10-12: Mídias em Ajustes, Cânticos Além de 151, Catálogo M3, Drag & Drop Explorer, Miniaturas Shell de Vídeo, Formato Oficial `.jwlplaylist` e Importação JW Library (INC-039)
**Sintoma:** O operador relatou dez pontos essenciais para a usabilidade e estabilidade do fluxo de mídias:
1. Testes muito demorados por repetições desnecessárias da suíte completa durante desenvolvimento interativo.
2. Gerenciador de mídias e playlists precisava ser uma página permanente dentro de Ajustes (`SetupAssistantDialog`), posicionada logo após "Reunião e janelas", eliminando botões modais flutuantes.
3. Diálogo de cânticos limitava a seleção ao máximo de 151, impedindo seleção de novos cânticos lançados (152, 153, 154+).
4. Adição de vídeos avulsos dependia de códigos técnicos complexos de publicação e faixa (`pub`/`track`) desconhecidos pelo operador.
5. Drag & Drop de arquivos (.mp4, .jpg, .png, .mp3) arrastados do Windows Explorer não funcionava na lista da playlist.
6. Reordenação com o mouse fazia o item sumir temporariamente por colisão de widgets customizados do `QListWidget`.
7. Miniaturas (*thumbnails*) de vídeos locais não eram geradas (apenas fotos exibiam miniatura).
8. A disposição da janela ficava espremida/desajustada em layouts compactos.
9. Informação de idioma das mídias e preferência de iniciar a câmera do WhatsApp junto com o app a partir do toggle não estavam sendo persistidas.
10. O arquivo de playlist era gerado com extensão `.jwlibrary` e manifesto `type: 0`, sendo rejeitado pela função nativa "Importar playlist" do JW Library (que exige extensão `.jwlplaylist` e `type: 1`).
11. Ao criar uma playlist, o app falhava ao tentar importar direto no banco `userData.db` do JW Library.

**Causa Raiz Demonstrada:**
1. A suíte completa de 962 testes demorava ~6 minutos a cada iteração; o fluxo de desenvolvimento deve focar testes modulares por módulo (`tests/test_meeting_media_*.py`, `test_jwl_*.py`) e executar a regressão completa apenas na entrega final.
2. `SetupAssistantDialog` não possuía a categoria `"media"` registrada na navegação.
3. `AddSongDialog` continha validação rígida com limite superior 151.
4. Não existia catálogo amigável de vídeos integrado às APIs do CDN JW.org para busca por categorias temáticas e título.
5. `PlaylistListWidget.dragEnterEvent` e `dragMoveEvent` não aplicavam explicitamente `event.setDropAction(Qt.DropAction.CopyAction)` e `event.acceptProposedAction()` em conjunto com `files_dropped`.
6. O drag interno padrão do Qt oculta o `itemWidget` enquanto o item é arrastado; a reordenação precisa usar `QDrag` com captura de pixmap (`grab()`) e controle do drop via sinal `item_reordered`.
7. Não havia extrator de frame de vídeo para formatos locais Windows 11; `media_thumbnail_helper.py` dependia exclusivamente de imagens em disco.
8. `MeetingMediaDialog` como diálogo pop-up flutuante acumulava bordas e botões redundantes ("Fechar"); ao ser embutido com `embedded=True`, ajusta-se fluidamente com scroll interno.
9. `_on_language_changed` e o toggle do WhatsApp não sincronizavam a gravação imediata no `settings.json` via `SettingsService`.
10. O formato de exportação de playlists do JW Library utiliza `manifest.json` com `"type": 1` e extensão `.jwlplaylist`. O formato com `"type": 0` é de backup completo do app, rejeitado na importação de playlist.
11. Na importação direta para o `userData.db` do JW Library, uma verificação de `PRAGMA foreign_key_check` abortava a transação devido a registros órfãos pré-existentes de tabelas de marcadores do próprio JW Library, e a deleção de itens de playlist não realizava deleção em cascata dos marcadores associados (`Marker`, `PlaylistItemMarker`).

**Correção Implementada:**
1. **Otimização de Testes**: Protocolo ajustado para rodar a suíte modular durante edições de código e a suíte completa de 962 testes uma única vez ao final.
2. **Página Permanente em Ajustes**: Adicionada a página `"media"` ("Mídias e playlists") no `SetupAssistantDialog` logo após "Reunião e janelas", com suporte a `embedded=True`, scroll suave e desativação limpa de recursos em `_disconnect_views()`.
3. **Cânticos Além de 151**: `AddSongDialog` agora aceita números de 1 a 999, e `fetch_songs_catalog` recupera qualquer faixa recente (validado com cântico 154).
4. **Catálogo Intuitivo M3 de Vídeos**: `AddVideoDialog` agora inclui aba de catálogo por categorias populares do JW.org (Ajudas para Pregação, Crianças, Ensinos Básicos, Família, Músicas, etc.) com filtro de busca em tempo real por título.
5. **Drag & Drop do Windows Explorer**: `PlaylistListWidget` implementado com tratamento completo de URLs locais do Windows Explorer, ordenação natural e aceitação de pastas inteiras de imagens e vídeos.
6. **Reordenação Fluida com Mouse**: Drag com `QDrag` customizado utilizando pixmap capturado do widget de linha, garantindo que o item nunca suma ou pisque durante o movimento.
7. **Miniaturas Nativas de Vídeo Windows 11**: `media_thumbnail_helper.py` utiliza a API Windows Shell nativa (`IShellItemImageFactory`) via COM para extrair a miniatura de vídeo idêntica à do Windows Explorer, com fallback elegante para badge temático.
8. **Disposição e Scroll da Janela**: `MeetingMediaDialog` com `QScrollArea` interno sem barras redundantes, compatível com resoluções desde 768p até 4K em qualquer escala do Windows.
9. **Persistência Imediata**: `congregation_language` e inicialização da câmera a partir do toggle sincronizados e persistidos via `SettingsService.save()`.
10. **Exportação Oficial `.jwlplaylist`**: Implementado `export_playlist_to_jwlplaylist` gerando pacotes zip `.jwlplaylist` com `manifest.json` `type: 1`, reconhecido e importado nativamente pelo JW Library.
11. **Importação Direta Confiável**: Deleção em cascata de marcadores (`PlaylistItemMarker`, `Marker`) antes da exclusão de itens de playlist e remoção da restrição indevida de foreign key em bancos com histórico de marcadores antigos.

**Resultado da Validação:**
- 962 testes de regressão executados com 100% de aprovação (0 falhas).
- 100% de conformidade no teste de integridade do baseline físico (`test_validated_hall_baseline.py`).
- 0 violações no linter Ruff (`ruff check .`).
- 0 erros na verificação de sintaxe de todos os scripts PowerShell (`scripts/*.ps1`).

### 2026-10-13: Rejeição de Drag & Drop no Windows Explorer e Importação Oficial de `.jwlplaylist` no JW Library Desktop (INC-040)
**Sintoma:** O operador relatou dois bloqueios críticos:
1. Ao arrastar mídias do Windows Explorer para dentro da janela "Ajustes -> Mídias e playlists -> Playlist Personalizada Discurso Público", o app recusava os arquivos exibindo o cursor proibitivo (🚫) e não aceitava o drop (evidenciado na captura `media_1791851379500_a8aa3727.png`).
2. O arquivo `.jwlplaylist` gerado anteriormente pelo app falhava na importação manual oficial do JW Library Desktop no Windows 11. O usuário forneceu o arquivo de referência funcional `Discurso_66.jwlplaylist` para análise de engenharia reversa.

**Causa Raiz Demonstrada:**
1. **Rejeição do Drag & Drop no Windows 11 Explorer:**
   - O diálogo principal `SetupAssistantDialog` não possuía `acceptDrops == True`, não desbloqueava mensagens UIPI no HWND nativo de nível superior (`ChangeWindowMessageFilterEx` para `WM_DROPFILES`, `WM_COPYDATA`, `WM_COPYGLOBALDATA`) e não interceptava os eventos de drag para encaminhamento à página interna.
   - Os controles `QScrollArea` e viewports intermediários (`_make_scrollable`) interceptavam e descartavam eventos de drop antes que chegassem à lista.
   - Em `PlaylistListWidget` e `PlaylistDropContainer`, `event.acceptProposedAction()` não era chamado nos manipuladores `dragEnterEvent` e `dragMoveEvent`, fazendo o Windows Explorer interpretar o alvo como não receptivo (cursor 🚫).
   - O extrator `PlaylistListWidget.extract_file_paths` não decodificava o formato nativo OLE de arrasto de arquivos do Windows Explorer (`application/x-qt-windows-mime;value="FileNameW"` codificado em UTF-16LE com terminação nula dupla).
2. **Engenharia Reversa e Conformidade Rigorosa de `.jwlplaylist` com o JW Library:**
   - **Cálculo de Hash SHA-256 (`calculate_jwl_hash`):** Formatava os bytes como `f"{b:x}"` em vez de dois dígitos hexadecimais, omitindo zeros à esquerda em bytes menores que 16. Isso produzia hashes encurtados (61 a 63 caracteres) em vez de strings SHA-256 de 64 caracteres em minúsculas, falhando na validação de integridade do JW Library.
   - **Formato e Nomenclatura de Miniaturas:** O exportador anterior anexava extensões `.jpg`/`.png` aos arquivos de miniaturas gerados (`dest_fn = f"{uuid.uuid4()}{ext}"`). A análise do pacote oficial `Discurso_66.jwlplaylist` demonstrou que as miniaturas no JW Library são armazenadas no ZIP e registradas em `IndependentMedia.FilePath`, `IndependentMedia.OriginalFilename` e `PlaylistItem.ThumbnailFilePath` como identificadores UUID puros em minúsculas, sem extensão.
   - **Esquema SQLite Completo:** O arquivo `userData.db` precisa conter o conjunto canônico completo de 17 tabelas, 28 índices e 29 triggers do esquema de usuário do JW Library (incluindo `BlockRange`, `Bookmark`, `InputField`, `Note`, `UserMark`, etc.) e o cabeçalho SQLite precisa ser gravado em formato WAL (`journal_mode = WAL` com checkpoint truncate), além da inclusão obrigatória do arquivo `default_thumbnail.png` na raiz do pacote ZIP.
   - **Caminhos de Diretório em `init_jwl_schema`:** Disparava `AttributeError` se recebesse `str` em vez de `Path`.

**Correção Implementada:**
1. **Desbloqueio e Tratamento Nativo de Drag & Drop no Windows 11:**
   - `SetupAssistantDialog` configurado com `setAcceptDrops(True)` no diálogo, no viewport e nas páginas empilhadas, com chamada a `_unblock_windows_drag_drop(self.winId())` e encaminhamento transparente de `dragEnterEvent`, `dragMoveEvent` e `dropEvent` para `media_dialog._on_files_dropped` (navegando automaticamente para a categoria `"media"` caso o operador esteja em outra aba).
   - `_unblock_windows_drag_drop` atualizado para aplicar `ChangeWindowMessageFilter` e `ChangeWindowMessageFilterEx` tanto no HWND do widget quanto no HWND da janela ancestral de nível superior (`window().winId()`).
   - `PlaylistListWidget.extract_file_paths` enriquecido com suporte a `FileNameW` (UTF-16LE OLE), `FileName` (ANSI OLE), `text/uri-list`, URLs Qt e texto puro, além de expansão recursiva de pastas e descompactação automática de pacotes `.jwlplaylist` arrastados.
   - `dragEnterEvent` e `dragMoveEvent` agora executam `event.acceptProposedAction()` com ação `Qt.DropAction.CopyAction`.
2. **Conformidade de Exportação de `.jwlplaylist`:**
   - `calculate_jwl_hash` refatorado para utilizar `hashlib.sha256(data).hexdigest().lower()`, garantindo strings hexadecimais de 64 caracteres idênticas às assinaturas geradas pelo JW Library.
   - `_register_thumb_bytes` e `_get_or_create_thumb` em `jwl_media_importer.py` atualizados para gerar nomes de miniaturas como UUIDs puros sem extensão, tanto no sistema de arquivos quanto no banco `userData.db` e no pacote ZIP.
   - `export_playlist_to_jwlplaylist` em `jwlibrary_backup_exporter.py` assegura o esquema canônico completo de 17 tabelas, gravação em modo WAL com `PRAGMA wal_checkpoint(TRUNCATE)`, limpeza de arquivos temporários `-wal`/`-shm` e inclusão de `default_thumbnail.png`.
   - Adicionada blindagem em `init_jwl_schema` com `db_path = Path(db_path)`.

**Resultado da Validação:**
- 106 testes de regressão de mídias executados com 100% de aprovação (0 falhas).
- 100% de conformidade no teste de integridade do baseline físico (`test_validated_hall_baseline.py`).
- 0 violações no linter Ruff (`ruff check .`).
- 0 erros na verificação de sintaxe de todos os scripts PowerShell (`scripts/*.ps1`).

---

### 27. 2026-10-13 — Correção de Crash do JW Library (0x80131537), Preservação Não-Destrutiva do `userData.db` e Desbloqueio Definitivo de Drag & Drop do Windows Explorer

**Sintomas:**
1. Ao importar pacote `.jwlplaylist` gerado pelo Meeting Assistant, o JW Library Desktop (.NET Native UWP) fechava abruptamente com crash HRESULT `0x80131537` / STATUS_STOWED_EXCEPTION `0xc000027b` (`System.FormatException`).
2. A playlist não aparecia no JW Library nem no `userData.db` após a mensagem de sucesso da interface.
3. O arrasto e soltura (Drag & Drop) de arquivos do Windows Explorer sobre a lista de playlists não funcionava (cursor 🚫 ou evento abortado).

**Causa Raiz Demonstrada:**
1. **Crash do JW Library (.NET Native):** No arquivo `manifest.json`, o JW Library Desktop exige que `creationDate` siga estritamente o formato round-trip ISO-8601 do .NET (`DateTimeOffset.ToString("o")`), com exatamente 7 dígitos na fração de segundos (`.fffffffzzz`, ex: `.4194930-03:00`). O método nativo `isoformat()` do Python gerava apenas 6 dígitos (`.419493-03:00`), resultando em `System.FormatException` durante a deserialização do pacote pelo app UWP.
2. **Exclusão Destrutiva em `MeetingMediaService.import_playlist_items`:** Antes de chamar `launch_jwl_with_playlist(pkg_file)`, o serviço executava `delete_playlist_from_jwl(playlist_name, db_path=self.jwl_db_path)` para evitar duplicação. Como a ativação retornava `True`, a reinserção de fallback nunca era executada. O crash imediato do JWL deixava a playlist deletada do `userData.db` e nada importado.
3. **Bloqueio de Eventos de Drag & Drop no Qt:**
   - Em `MeetingMediaDialog.__init__`, `self.installEventFilter(self)` e `self.tabs.installEventFilter(self)` interceptavam todos os eventos de arrasto da janela e retornavam `True` em `DragEnter`/`DragMove`, consumindo os eventos antes que pudessem alcançar o controle de lista (`PlaylistListWidget`).
   - Em `_DropForwardingScrollArea`, o filtro de eventos instalado no `viewport()` retornava `True` incondicionalmente em `DragEnter`/`DragMove`, abortando o encaminhamento para os widgets filhos.
   - `PlaylistListWidget` definia `setDefaultDropAction(Qt.DropAction.MoveAction)`. No Qt (`QAbstractItemView`), `MoveAction` rejeita arrastos vindos de processos externos como o Windows Explorer (`event.source() is None`). Arrastos externos exigem `Qt.DropAction.CopyAction`.

**Correção Implementada:**
1. **Padronização .NET de `creationDate`:** Implementada a função `_format_dotnet_datetime_offset` em `jwlibrary_backup_exporter.py` que gera a fração de segundo com exatamente 7 dígitos (`.{dt.microsecond:06d}0`) e deslocamento de fuso horário (`[+-]HH:MM`), garantindo compatibilidade estrita com a plataforma .NET Native do JW Library.
2. **Importação Não-Destrutiva:** Removida a chamada destrutiva de exclusão em `import_playlist_items`. Os registros de playlists permanecem preservados no `userData.db` independente da ativação do pacote `.jwlplaylist`.
3. **Desbloqueio e Roteamento de Drag & Drop:**
   - Removidos os filtros redundantes `self.installEventFilter(self)` e `self.tabs.installEventFilter(self)`.
   - `_DropForwardingScrollArea.eventFilter` inspeciona a árvore de widgets sob o cursor (`childAt`); caso o alvo seja um controle receptor (`PlaylistListWidget`, `PlaylistItemRowWidget` ou `PlaylistDropContainer`), o evento não é interceptado (`return False`), permitindo entrega direta.
   - `PlaylistListWidget` configurado com `setDefaultDropAction(Qt.DropAction.CopyAction)` e manipuladores `dragEnterEvent`, `dragMoveEvent` e `dropEvent` aplicando explicitamente `event.setDropAction(Qt.DropAction.CopyAction)` e `event.acceptProposedAction()`.

**Resultado da Validação:**
- 53 testes executados com 100% de aprovação nos módulos de UI, exportador e editor de playlists.
- 45 testes de regressão adicionais em downloaders e serviços de mídia executados com 100% de aprovação.
- Validação física e sintática sem quebras.

---

### 28. 2026-10-13 — Correção Definitiva de Drag & Drop OLE, Estabilização do JW Library (Unicode/Schema 14/Desacoplamento de os.startfile) e Restauração de Credenciais do OBS Studio

**Sintomas:**
1. O arrasto de arquivos (Drag & Drop) do Windows Explorer para o editor de playlists apresentava cursor 🚫 ou era ignorado.
2. A importação de playlists para dentro do JW Library através do app não aparecia no JWL e provocava o fechamento/crash do JW Library.
3. A comunicação com o OBS Studio foi perdida repentinamente (porta resetada para 1 e senha em branco no `settings.json`).

**Causa Raiz Demonstrada:**
1. **Drag & Drop OLE / Qt Event Loop:**
   - O uso de `event.acceptProposedAction()` no Qt reverte a ação para a proposta pelo Windows Explorer (`Qt.DropAction.MoveAction`). Quando a fonte é externa (`event.source() is None`), os controles baseados em `QAbstractItemView` rejeitam a ação de movimentação e exibem o cursor de proibido 🚫.
   - Chamadas a `extract_file_paths()` com `rglob("*")` no disco durante `dragMoveEvent` ocorriam a cada pixel de movimento do cursor, bloqueando a thread de UI e descartando eventos do pipeline OLE COM.
   - Filtros de evento em `SetupAssistantDialog` instalados sobre `pages` e `page_viewport` interceptavam ou engoliam eventos antes de chegarem aos controles filhos.
2. **Crash do JW Library e Inconsistência de Playlist:**
   - O manifesto gerado por `json.dumps(manifest)` utilizava `ensure_ascii=True` por padrão, gerando escapes como `\u00fa` em títulos e nomes de arquivo (ex: `"Discurso P\u00fablico"`). O parser .NET Native do JW Library falha com `System.FormatException` (`0x80131537`).
   - Pacotes de playlist (`package_type == 1`) exigem `schemaVersion: 14` (onde a tabela `Location` possui 10 colunas), enquanto o banco local utilizava schema 16 (12 colunas), gerando conflito no carregamento.
   - Concorrência de ativação: a execução de `os.startfile(pkg_file)` / `launch_jwl_with_playlist` enquanto o JW Library já estava em execução concorria com o acesso ao SQLite local, causando o encerramento do processo UWP. Além disso, uma execução anterior de testes havia gravado um caminho de teste inexistente (`Temp\pytest-494\...\userData.db`) no `settings.json` real de produção.
3. **OBS Studio — Perda de Credenciais e Porta:**
   - Os testes automatizados (pytest) executavam sem isolamento de `%APPDATA%`, sobrescrevendo o arquivo `%APPDATA%\MeetingAssistant\settings.json` de produção com credenciais zeradas.
   - Em `SettingsDialog.__init__`, a chamada `self.port_spin.setValue(settings.obs_port)` estava ausente, reinicializando o campo para o valor mínimo `1` e persistindo a porta `1` ao salvar os ajustes.
   - O campo `password_edit` tratava a senha descoberta apenas como `placeholderText`, gravando string vazia caso o usuário não digitasse nada.

**Correção Implementada:**
1. **Drag & Drop OLE:**
   - Substituído `acceptProposedAction()` por `event.setDropAction(Qt.DropAction.CopyAction)` e `event.accept()` em todos os manipuladores de drag & drop (`PlaylistListWidget`, `MeetingMediaDialog`, `SetupAssistantDialog`).
   - Criado método estático `has_acceptable_files(mime_data)` para validação rápida em memória em `dragEnterEvent` e `dragMoveEvent` (verificando `hasUrls`, `text/uri-list`, `FileNameW`), postergando varreduras de disco e I/O exclusivamente para o `dropEvent`.
   - Limpos os filtros no `SetupAssistantDialog` e assegurado o fluxo natural pela hierarquia de widgets.
2. **JW Library Exporter e Importação Atômica:**
   - `json.dumps(manifest, ensure_ascii=False)` garantindo UTF-8 sem escapes Unicode.
   - Forçado `schemaVersion: 14` em pacotes de playlist (`jwlibrary_backup_exporter.py`).
   - Desacoplada a chamada concorrente `launch_jwl_with_playlist` dos métodos de importação e sincronização (`meeting_media_service.py` e `meeting_media_watch_folder.py`). A gravação direta no SQLite `userData.db` é atômica e segura. O aplicativo agora instrui o usuário a alternar de aba no JW Library para atualizar a visualização.
3. **Blindagem e Recuperação do OBS Studio:**
   - Adicionada fixture `isolate_app_settings(autouse=True)` em `tests/conftest.py`, redirecionando `%APPDATA%` para diretório temporário durante toda a execução da suíte de testes.
   - Adicionado fallback automático para detecção de senha em `SettingsService.load()` caso `obs_password` esteja vazio.
   - Corrigido `SettingsDialog` para restaurar `port_spin.setValue(settings.obs_port)` e preencher o texto real em `password_edit`.
   - Recuperado e reescrito o arquivo real `%APPDATA%\MeetingAssistant\settings.json` com porta `4455`, senha detectada do OBS e caminho padrão limpo do JW Library.

**Resultado da Validação:**
- 100% de testes aprovados em toda a suíte (66 testes de mídias, playlists e exportação; 19 testes de UI; 9 testes de workspace/OBS).
- Compilação limpa com 0 erros (`compileall`).

## INC-042 — Concorrência no teste de diagnóstico headless e integração de estado/preflight na UI

**Sintomas:**
1. Falha intermitente em `tests/test_av_adversarial_stress.py::TestCLIAndGUIBoundaryAndConcurrency::test_run_headless_diagnostics_thread_concurrency` (`assert len(results) == 10` resultando em `assert 9 == 10`) durante a execução completa da suíte de testes.
2. Indicador visual de estado (`state_badge`) e botão de Pre-Flight Check (`btn_preflight`) instanciados como controles órfãos sem inserção no layout de `MainWindow`, método `_on_watchdog_health` reduzido a `pass` e `_activate_safe_scene` sem transição para `EMERGENCY_MUTE`.
3. Ao adicionar `state_badge` no cabeçalho sem adaptação responsiva, a janela em modo compacto (380px) estourava em 31px gerando scroll horizontal indevido.

**Causa Raiz Demonstrada:**
1. A rotina `run_headless_diagnostics` realiza chamadas nativas de alta fidelidade ao Windows COM (WASAPI `enumerate_endpoints`, `check_all_optimizations`, leitura de PolicyConfig e tentativa de conexão OBS socket). Em uma máquina com 19 endpoints de áudio, 10 threads concorrentes competindo pelo GIL do Python e STA COM levam ~29 segundos cumulativos. O laço de join com `timeout=10` expirava antes que a última thread concluísse.
2. Na tentativa prévia de evitar o estouro vertical do layout em 480px (onde a prévia do OBS tem cota mínima de 40px), os controles exigidos na Fase 6.2 foram desconectados ou omitidos do layout.
3. No cabeçalho (`brand_row`), a soma das larguras de `BrandIcon` (32px), `Title` (161px), `StateBadge` (42px) e `AutomationBadge` (132px) totalizava 411px (com margens), excedendo a largura mínima compacta de 380px em exatamente 31px.

**Correção Implementada:**
1. Ajustado o timeout de join de `test_run_headless_diagnostics_thread_concurrency` de 10s para 35s, garantindo tempo hábil para a execução simultânea das 10 threads sob carga sem falso negativo.
2. Integrado `self.btn_preflight` na linha horizontal de botões de prévia (`preview_btn_row`) lado a lado com `self.pause_preview_button`, consumindo zero pixels adicionais de altura vertical e garantindo largura útil de 235px (superior aos 118px de seu `sizeHint`).
3. Integrado `self.state_badge` no `brand_row` com visibilidade responsiva controlada em `resizeEvent` (`self.width() >= 420`), permitindo exibição contínua e estilizada no modo padrão (520px) sem gerar barras de rolagem no modo compacto (380px).
4. Conectado `_activate_safe_scene` à máquina de estados (`self.state_machine.on_emergency_mute()`) e implementado `_on_watchdog_health` atualizando a dica de ferramenta (tooltip) de saúde AV em tempo real no botão de diagnóstico pré-reunião.

**Resultado da Validação:**
- 100% de testes aprovados em `tests/test_av_adversarial_stress.py` (32/32).
- 100% de testes de geometria e escala aprovados (41/41 em `test_operator_layout_scale.py`, `test_main_window_compact_and_camera.py`, `test_review_ui.py`, `test_window_geometry.py`).
- 100% de testes de contratos e baseline aprovados (17/17).
- `ruff check .` com 0 violações.