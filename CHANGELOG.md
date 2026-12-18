# Histórico de alterações

## [1.2.7] — Modo WhatsApp Web em Navegador Isolado, Roteamento de Áudio Dedicado e Economia de CPU/RAM — 17/12/2026

- **Launcher Isolado do WhatsApp Web (`whatsapp_web.py`):** Novo perfil dedicado (`%LOCALAPPDATA%\MeetingAssistant\WhatsAppWebProfile`) em modo aplicativo (`--app=`), com pré-autorização de câmera, microfone e notificações, mantendo login salvo separadamente das abas pessoais do operador.
- **Ajustes, Início e Encerramento de Reunião:** Novos campos em `SettingsDialog` (`whatsapp_mode`, `whatsapp_web_url`, `whatsapp_browser_executable`), lançamento automático em `MeetingLauncherService` e encerramento seletivo em `MeetingShutdownService` somente para os PIDs do perfil isolado.
- **Roteamento WinRT e Botão Mudo Padrão para o WhatsApp Web:** `find_app_audio_pids("WhatsApp.exe")` passa a incluir `find_whatsapp_web_pids()`, permitindo que `app_audio_router.py` e `WhatsAppAudioGuard` isolem e silenciem/liberem o áudio da chamada no navegador sem vazar para o Salão ou Zoom.
- **Redução de Consumo de CPU/RAM:** Em `whatsapp_mode == "web"`, `MainWindow` pula o autostart da câmera nativa em software (`meeting-assistant-camera.exe`) para que o navegador utilize diretamente a `OBS Virtual Camera`.

## [1.2.6] — Microfones Zoom+WhatsApp Simultâneos, Roteamento Nativo Sem `svcl`, Nomes AV, Ducking JWL e Janela Operador Zoom (`INC-044`) — 17/12/2026

- **Desbloqueio de Microfones Zoom + WhatsApp (`AudioDG SysFx=0` + `IPolicyConfig` + `AudioPolicyConfig`):** Restauração do mixer/conversor compartilhado (`PKEY_DISABLE_SYS_FX = 0`) nos cabos `VB-Audio` e interfaces `USB PnP`, implementação de roteamento por processo nativo no Windows 11 via `combase.dll` (`Windows.Media.Internal.AudioPolicyConfig`, incluindo filhos `msedgewebview2.exe` do WhatsApp) sem exigir `svcl.exe`, e isolamento automático do Microfone Padrão do Windows fora do `Cable A`.
- **Correção de Nomes Padronizados e Relatório AV:** Iteração estrita sobre `ALL_PROJECT_ROLES` em `av_setup_dialog.py` (eliminando renomeação acidental para slugs `v_out_wapp`/`mesa_in` e duplicação no relatório), recuperação automática de slugs em `identify_endpoint_role()` e filtro `ep.is_active` em `check_sample_rates()`.
- **Silenciamento Real da Mesa Durante Vídeos e Cânticos:** Correção de `_PycawSession.get_peak_value()` via `_ctl.QueryInterface(IAudioMeterInformation)` em `windows_audio.py`, hold anti-pausa de 3,6s em `media_ducking.py` (imagens permanecem com microfone aberto) e muting seguro de fontes extras `wasapi_input_capture` em `obs_audio.py`.
- **`Zoom → Salão` Sem Janela Preta Oculta:** Exclusão de stubs invisíveis/cloaked (`visible=False`) mantidos pelo Zoom quando o modo de dois monitores do Zoom está desativado, projetando na 2ª tela a janela visível do operador maximizada com suas pinagens.
- **Padrão Oficial de Áudio e Proteção Contra Muting Acidental no OBS:** Novo botão **⭐ Aplicar Padrão Recomendado (Salão)** em `AudioSetupDialog` (configurando Mesa USB, `JW Library`, `Zoom`, `Cable B`, `priority: 2`, `Noise Gate` e `Compressor`), persistência de `audio_microphone_id`, `audio_applications` e `audio_extra_filters` em `AppSettings`, e validação prévia completa antes de `mute_managed()` em `obs_audio.activate()`.

## [1.2.5] — Correção `ReadWriteSubTree` no Assistente AV, Cabos `V-OUT`, `Zoom → Salão` e Layout — 17/12/2026

- **Escrita no Registro `MMDevices` (`INC-042`):** Correção do segundo argumento de `OpenSubKey` para `[Microsoft.Win32.RegistryKeyPermissionCheck]::ReadWriteSubTree` em `windows_transmission_optimizer.py` e `windows_core_audio.py`, eliminando a exceção `.NET` `"Não é possível gravar na chave do Registro"` e aplicando efetivamente todas as otimizações e renomeações de dispositivos.
- **Compatibilidade `V-OUT`/`V-MIC` e Visibilidade dos Controles de Áudio:** Inclusão de `"v-out"`/`"v-mic"` nos filtros de cabos virtuais em `audio_routes.py` e `obs_audio.py`, abertura automática da aba **Envio** em `AudioSetupDialog` quando nenhuma fonte tem filtros prontos, salvamento imediato de *"Silenciar mesa durante mídias"*, alerta explícito em falha de **Salvar ajustes** e empacotamento de `win32com.client` em `MeetingAssistant.spec`.
- **Seleção da Janela Real da Reunião em `Zoom → Salão`:** Exclusão da janela de hub/launcher vazia `ZPPTopWndClass` (*Zoom Workplace* sem controles/views de reunião) em `zoom_hall_service.py`, projetando a janela efetiva da reunião (`ConfMultiTabContentWndClass` / `ZPContentViewWndClass`).
- **Preservação do Layout do Botão `Zoom → Salão`:** Remoção de `button.setText(...)` no botão de ícone `OperatingMode.ZOOM` em `MainWindow._on_zoom_hall_active`, mantendo a largura original da mesa de corte e atualizando apenas o tooltip.

## [1.2.4] — Correção de Escrita `MMDevices` sob UAC no Assistente AV (`INC-042`) — 17/12/2026

- **Correção do Erro `código 1` nas Otimizações de Transmissão e Dispositivos AV:** Substituição de `Set-ItemProperty` por abertura explícita com `[System.Security.AccessControl.RegistryRights]::SetValue` nos scripts PowerShell elevados de `windows_transmission_optimizer.py` e `windows_core_audio.py`, respeitando a ACL `SetValue, ReadKey` das chaves `MMDevices` do Windows 11.
- **Diagnóstico de Erro Elevado:** Captura da mensagem real de falha do script elevado para diferenciá-la de cancelamento do prompt UAC pelo usuário.

## [1.2.3] — Correção da Pipeline de Release e Restauração de `update_service` / `MeetingAssistant.iss` — 17/12/2026

- **Desbloqueio do Build Windows Release:** Restauração de `update_service.py` (remoção de erro de sintaxe de string tripla que travava `MeetingAssistant.exe --self-check` em diálogo modal no CI), limpeza de duplicações em `release_check.py`, correção da diretiva `RestartApplications=no` em `packaging/MeetingAssistant.iss` e adição de timeout de 60s no `--self-check` do `release.yml`.
- **Empacotamento em `windows-2022`:** Ajuste de `scripts/ensure-jwl-capture.ps1 -PackageOnly` para permitir preparação do pacote JWL no runner de build do GitHub Actions.

## [1.2.1] — Plugin JWL Integrado ao Instalador e Reparo no App Empacotado — 17/12/2026

- **Plugin JWL incluído no Instalador (`.exe`):** O workflow de build (`release.yml`) e o instalador Inno Setup (`packaging/MeetingAssistant.iss`) agora incluem e instalam automaticamente o pacote verificado `jwl-capture` (`meeting-assistant-jwl-capture.dll`) na pasta do OBS durante a instalação completa.
- **Reparo pelo App Empacotado:** `obs_plugins.install_jwl_plugin()` e `packaged_native.install_bundled_jwl()` agora executam o instalador embutido `jwl-capture\install-jwl-capture.ps1` com elevação UAC quando o app roda empacotado, permitindo instalar ou reparar o plugin JWL diretamente pelos Ajustes sem precisar de pasta `scripts/`.
- **Diagnóstico de Falha Aprimorado:** `_source_script()` em `obs_plugins.py` exibe o detalhe real retornado pelo PowerShell em caso de erro.
- **Cobertura de Testes:** Total de 1009 testes automatizados aprovados e zero violações no Ruff.

## [1.2.0] — Retorno Instantâneo de Mídia, Estabilidade de Layout, Preflight Resiliente e v2-Hardened — 25/10/2026

- **Retorno Instantâneo de Mídia Externa:** Eliminação do atraso de 10 segundos ao interromper mídia externa. Ocultação imediata do popup de controle, elevação prioritária da saída da 2ª tela do JW Library (`HWND_TOPMOST` e `SW_RESTORE`), reativação instantânea do guardião do Zoom/JWL e transição ágil no OBS para a cena Palco.
- **Resiliência com Navegadores Modernos:** Ajuste fino na restauração de janelas para Chrome e Edge, contornando discrepâncias de estilos DWM na verificação de bordas e eliminando o erro de timeout de 2,5s / "Repetir retorno". Proteção do subprocesso UIA contra `BrokenPipeError` e `EOFError`.
- **Estabilidade Visual e Prevenção de Deslocamento de Tela:** Implementação de `_MainContentScrollArea` com desacoplamento de `ensureWidgetVisible`, evitando que o Qt role a tela para baixo ao focar botões após o fechamento de janelas e mantendo os botões de controle de apresentação sempre acessíveis.
- **Fixação do Indicador de Automação:** Fixação da altura do status da automação em 24px com `setWordWrap(False)` e tamanho fixo, impedindo pulos verticais ou quebras nos botões de controle de emergência; telemetria exibida em linha única concisa com detalhes completos no tooltip.
- **Diagnóstico Pré-Reunião (Preflight / Checar Ambiente):** Correção de falso-positivo de câmera com chamadas thread-safe no `ObsController` via `_client_lock`, autodetecção resiliente de senhas do WebSocket do OBS e detecção de monitores com fallback para `QApplication.screens()`. Adição de feedback visual com cursor de espera e desativação temporária do botão durante o teste.
- **Arquitetura v2-Hardened Integrada:** Máquina de estados com separação entre Imagem e Vídeo, fail-safe no encerramento (`emergency_restore_on_exit`) para garantir microfones desmutados no OBS, resolução nativa de janelas UWP (`ApplicationFrameHost.exe`), algoritmo anti-pausa dramática de áudio (4,5s) e central de mídias de reunião (downloads, watch folder e backups do JW Library).
- **Cobertura de Testes de Regressão:** Total expandido para 1005 testes automatizados (100% aprovados), com preservação rigorosa do baseline protegido do Salão e zero violações de linter.

## [1.1.0] — Assistente de AV e Otimização de Transmissão — 11/10/2026

- **Assistente de Áudio e Vídeo Integrado (AV Setup):** Nova suíte de verificação automatizada, diagnóstico de latência e provisionamento com 1 clique acessível em `Ajustes → Assistente AV` e via scripts autônomos (`run_av_setup.ps1` e `av_setup_tool.py`).
- **Roteamento de Áudio por Processo no Windows:** Vinculação nativa de aplicativos (Zoom, WhatsApp, JW Library, navegadores) a dispositivos específicos usando APIs do Windows Core Audio / MMDevice / PolicyConfig, evitando desvios para saídas padrão indesejadas.
- **Provisionamento e Isolamento no OBS Studio:** Provisionamento idempotente de cenas e fontes de áudio alinhadas à matriz oficial de roteamento; inclusão da fonte `Meeting Assistant - Mesa`; garantia de fontes mutadas e sem monitoramento na criação; exclusão de fontes de processo da faixa 6 de gravação mestre para manter a pureza do registro da reunião.
- **Otimizações de Transmissão para Windows 11:** Otimização de TCP/QoS, Network Throttling Index, prioridade de pacotes de áudio/vídeo e desativação de ducking do sistema (`Zero Ducking`) mantendo o isolamento de HKCU sem contaminação por perfil elevado de Administrador.
- **Remediação de Auditoria e Estabilidade (F1–F9):** Desacoplamento de threads em fechamento de janelas com encerramento gracioso, cancelamento cooperativo, conexão resiliente de erros a alertas da interface, confirmação explícita antes de reiniciar serviços do sistema (`Audiosrv`), e ciclo COM isolado por thread.
- **Cobertura de Testes de Regressão:** Bateria expandida para 851 testes automatizados (100% de sucesso), incluindo testes de stress adversarial, fluxos e2e, roteamento e baseline do Salão.

## [1.0.0] — Versão Oficial de Lançamento — 09/10/2026

- **Lançamento Oficial 1.0:** Consolidação de todas as melhorias e correções dos ciclos de homologação física e testes automatizados.
- **Preview de Vídeo Estabilizado:** Aumento do timeout de transferência no named pipe em WindowsPipe.transfer() de 400 ms para 1500 ms, eliminando falso-positivo de TimeoutError e desconexões repetidas sob carga de processamento do OBS.
- **Pausa de Prévia:** Inclusão do botão ⏸️ Pausar Prévia no painel principal, permitindo desativar o leitor e a renderização Qt para economizar recursos de CPU e memória quando desejado.
- **Iconografia e Mesa de Corte:** Botões de modo de apresentação com ícones exclusivos e proporcionais (Texto do Ano, Palco, Mídia e Zoom → Salão com monitor duplo). Crachás de status com ícone oficial do OBS Studio em 256×256 e ícone composto Zoom/Tela 2.
- **Organização do Painel do Sistema:** Mic Zoom no topo junto com controle de câmera; Volumes e Ajustes na linha inferior; botão de câmera com ícone do WhatsApp no final via alinhamento RightToLeft.
- **Áudio em Tempo Real:** Aba unificada de Volumes com controle de ganho, sincronia de atraso (ms) para alinhamento com câmeras IP, e filtros (Compressor, Noise Gate, Redução de Ruído).
- **Mídia Externa Confiável:** Apresentação e restauração de players/navegadores no segundo monitor com controle de prioridade e confirmação de retorno seguro ao JW Library.
- **Arquitetura 64-bit e Validação:** Ambiente Python 3.12 64-bit, componentes nativos x64, 100% de sucesso nos 655 testes de regressão do projeto.

## Não lançado — restauração nativa antes da projeção externa — 08/10/2026

- Reaberto INC-033: após entrega `e072427`, o operador relatou o mesmo erro,
  agora sem mover o player para a segunda tela. Falta diagnóstico desse ensaio.
- Corrigida restauração que reaplicava WS_MINIMIZE/WS_MAXIMIZE do snapshot:
  aguarda o pedido assíncrono e lê estilos atuais antes de alterar a borda.
  JWL só cede o monitor depois dessa confirmação; disposição original preservada.
- Falhas distinguem restauração, posição, cessão JWL, cloaking e exposição;
  exceções nativas indicam etapa/tipo/código sem texto privado.
- Escrita de estilo usa WinDLL tipado, liberando o GIL e verificando erro nativo;
  a primeira prova Windows detectou travamento no wrapper Python anterior.
- Regressões modelam flags reais e fila de mensagens; prova nativa Windows usa
  HWNDs de teste próprios, em processo separado, para estados normal/min/max.

Código Python candidato, sem nova DLL/compilação/versão. Aceite físico pendente.
[Teste e exportação do diagnóstico](docs/external-media.md).

## Não lançado — cessão persistente e controles externos — 08/10/2026

- Reaberto INC-033 após falha física de `7a5f7db`. Só a saída secundária JWL
  cede o monitor durante mídia externa; frame/PID UWP revalidados, posição e
  borda JWL preservadas. Acompanhamento contínuo confirma a apresentação.
- Popup no primeiro monitor: Reproduzir, Pausar, Maximizar e Parar mídia;
  Chrome/Edge também têm Tela cheia do vídeo por controle acessível da página.
  Comandos respeitam estado e janela escolhida, sem F/Espaço/teclas globais.
- Parar/X coordena mídia, Program, player ao primeiro monitor e confirmação JWL.
  Cancelamento/prazo do processo UIA e limpeza de encerramento preservam a saída.
  Falha de pausa/parada fica explícita mesmo depois de recuperar as janelas.

Núcleo protegido, áudio, DLLs e versões preservados. Código Python candidato;
sem compilação ou release. [Teste físico e limites](docs/external-media.md).

## Não lançado — prioridade e retorno da Mídia Externa — 08/10/2026

- Player externo confirma exposição no Salão, além da geometria. A saída JWL
  identificada cede prioridade sem alterar bordas/tamanho. Uma tentativa de
  ativação explícita; recusa não é anunciada como sucesso.
- Visibilidade conferida novamente após preparar OBS, antes de pedir Program.
  Retorno restaura Program/posição/estado do player com confirmação assíncrona
  e só libera a automação após confirmar JWL.
- Botão usa o estado do serviço e mostra Cancelar mídia, Parar mídia,
  Retornando ou Repetir retorno. Diagnóstico inclui exposição e retorno nativo,
  sem títulos/URLs. Worker que concluiu sua operação não bloqueia novo ciclo
  apenas por ainda estar terminando a emissão do resultado.

Guardião e Forçar JWL confirmados no retorno após entrega `8937c75` (hash local
não enviado). Núcleo protegido preservado. Este ajuste externo exige ensaio
físico próprio. Sem compilação, DLL, versão ou instalador novos.
[Roteiro](docs/external-media.md), INC-033/034.

## Não lançado — retorno manual JWL e geometria dos Ajustes — 07/10/2026

- Forçar JWL Telão usa o retorno confirmado existente, preservando o estado
  ativo/pausado da automação. Removidas referências a configurações e widgets
  inexistentes; falhas não são anunciadas como sucesso.
- Com mídia externa em andamento, o botão solicita o retorno pelo serviço
  externo, sem sobrepor a restauração de Program/player/JWL.
- Ajustes isolam as restrições de altura das páginas num viewport. Navegação,
  rodapé e ações de áudio continuam acessíveis, com a rolagem interna existente.
- Regressões verificam cliques reais, exceções nos slots, tamanho aceito pelo
  Qt e ausência de avisos de geometria no ensaio nativo de quatro escalas.

Sem compilação, DLL ou instalador novo. Forçar JWL confirmado no retorno seguinte;
geometria dos Ajustes mantém ensaio específico pendente. INC-034/035 registram
causas demonstradas e os limites.

## Não lançado — ícones e mídia externa — 07/10/2026

- Documentado o aceite da organização de Ajustes na revisão `7a7697a`.
  Botões Volumes/Ajustes recebem ícones SVG, preservando rótulos e posição.
- Mídia Externa confere OBS antes de mover a janela e restaura players minimizados
  antes de consultar a lista de captura. Revalida identidade e título atual.
- Seletor por índice distingue opções com o mesmo texto. Captura ainda recusa
  títulos ambíguos e monitor inteiro; comparação respeita capitalização do OBS.
- Cancelamento aguarda operações pendentes; falha retorna player/JWL e preserva
  o motivo. Resultados antigos e pedidos de cena anteriores à suspensão são descartados.
- Diagnóstico por ação registra sucesso/falha sem títulos/URLs da mídia.

Sem versão/release, compilação ou DLL nova. Ensaio físico de mídia externa
pendente; [roteiro](docs/external-media.md) e INC-033 registram os limites.

## Não lançado — Ajustes unificados e manutenção do OBS — 07/10/2026

- Uma janela por categorias: Reunião e janelas, OBS e vídeo, Áudio,
  Instalação e plugins e Diagnóstico. Foto, fontes e câmera ficam na categoria
  de vídeo; filtros/atraso ficam recolhidos na configuração de envio de áudio.
- Botão Volumes no painel abre diretamente os ganhos, sem acrescentar linha
  ao painel. Ganho de −30 a +18 dB; aplicação confirmada, independente da rota.
- Verificação OBS somente de leitura e conclusão incremental de cenas,
  fontes e vínculos ausentes. Preserva mapeamentos, fontes pessoais, fontes
  desativadas e envio existente; conflitos/pendências não são sobrescritos.
- Reparar estrutura de áudio não silencia mais fontes existentes. Novas fontes
  começam silenciadas, com seleção e ativação explícitas.
- Instalação explícita dos plugins na mesma janela. Audio Monitor usa ZIP
  oficial 0.10.1, SHA-256, backup e verificação posterior; JWL/câmera usam os
  componentes prontos do fluxo Python, sem compilação.
- Salvamento geral parte dos ajustes atuais, preservando ganhos já confirmados.
  OBS só é reconfigurado quando sua conexão muda. Avisos para edições/foto pendentes.
- Regressões Qt/OBS simulado incluem repetição, falhas parciais, preservação de
  envio, cliques dos botões e layouts em 100%, 125%, 150% e 200%.

Nenhuma mudança em DLLs, versão ou instalador. Organização da interface aceita
na revisão `7a7697a`; manutenção/plugins/escuta mantêm ensaios próprios,
separados do aceite histórico JWL. [Mapa e testes](docs/settings-workspace.md).

## Não lançado — captura JWL por HWND e registro de aceite — 07/10/2026

- Fonte independente **Meeting Assistant - JWL (HWND)** distingue a saída
  secundária mesmo com títulos duplicados/vazios. Reutiliza Windows Graphics
  Capture do OBS; não captura monitor nem áudio.
- Vínculo valida identidade/geração, relação UWP e monitor. Migração preserva
  fontes; perda de alvo não procura outra janela pelo título.
- DLL pronta no componente `jwl-capture-v1.1`, download e hashes fixados pelo
  fluxo Python. Requer Windows 11 x64, OBS 31.0.3+ e Direct3D 11.
- Operador confirmou funcionamento após atualizar em 07/10/2026. Aceite
  limitado ao uso relatado; matriz de reinícios/monitor permanece por cenário.
- Registrados 31 incidentes, soluções e aprendizados em
  [incident-history.md](docs/incident-history.md), complementando o registro de decisões.
- Guias corrigidos para captura HWND, guardião condicionado à automação,
  separação de foto/calibração e atualização Git que preserva trabalho local.

O lote de documentação não altera código, DLLs, versão ou instalador. O
instalador já publicado não contém a nova captura; desenvolvimento usa Git/Python.

## Não lançado — configuração de áudio simplificada — 03/10/2026

- Corrigida enumeração de cabos virtuais: estado Enum do pycaw era comparado com
  inteiro, descartando dispositivos ativos da lista.
- Tela separada em Envio, Volumes e Ajuda; aplicativos extras ficam recolhidos.
- Abertura e Atualizar lista consultam o OBS sem silenciar o envio existente.
- Ganho de uma fonte pode ser salvo separadamente, com leitura de confirmação e
  restauração em falha, preservando dispositivos, mute e roteamento.
- Ativar envio explica e foca campos pendentes; segundo cabo permanece obrigatório
  para enviar participantes Zoom ao WhatsApp sem retorno ao próprio Zoom.
- Regressões incluem dispositivos Enum, cliques Qt, dois perfis, filtros e layout.
  Áudio físico e escuta remota desta revisão ainda exigem teste do operador.

## 0.6.0 — em avaliação

- Checkpoint da release estável 0.5.1 antes das mudanças.
- Contraste de abas e fechamento unificado do assistente; formulário incorporado não modal.
- Preview 480×270 independente dos comandos, até 20 FPS e descarte de quadros atrasados.
- Texto do Ano substitui Fundo; painel separa preview OBS de recepção remota.
- Contingência verifica a fonte e usa Texto do Ano diante de falha ou estado inconclusivo.
- Câmeras de rede, USB/captura e fontes existentes vinculadas a Palco.
- Controle do próprio microfone Zoom por acessibilidade, com confirmação de estado.
- Painel de preparação, recuperação, medidores, passagem de operador e encerramento assistido.
- Perfis sem credenciais, consulta de versões, treinamento isolado e atalhos globais opcionais.
- Pesquisa de download por idioma com importação assistida no JWL, sem player próprio.
- Novas integrações aguardam aceite físico; núcleo protegido permanece intacto.

## 0.5.1 — publicada em 24/09/2026

- Pré-verificação separa instalação, conexão, configuração e confirmação do operador.
- Falhas parciais de consulta preservam resultados obtidos; erros não expõem credenciais.
- Guia curto de operação, matriz de recuperação e atualização/retorno de versão.
- Áudio e câmera IP no equipamento atual confirmados pelo responsável em 24/09/2026.

- Diagnóstico local por padrão, sincronização opcional e exportação textual para revisão.
- Falhas de disco no diagnóstico isoladas da operação e fila de eventos limitada.
- Recuperação de configurações inválidas com preservação do original e aviso ao operador.
- Empacotamento em pasta consistente, metadados de versão e teste do executável no CI/release.
- Pesquisa comparativa e critérios objetivos para concluir a versão operacional.
- Núcleo validado JWL ↔ Zoom ↔ Salão e seus fingerprints preservados.
## Não lançado — áudio Zoom/WhatsApp e câmera na tela principal — 01/10/2026

- Inicializacao verifica Python 3.12 estavel x64 antes do pip; se `.venv` for
  incompativel, preserva backup e recria com 3.12. Confirma o interpretador base
  antes de alterar o ambiente existente. Mesma verificacao no setup de desenvolvimento.

- Corrigida restricao impossivel de versao pycaw no Windows; dependencia fixada
  em 20240210, com as interfaces de sessao usadas pelo controle de audio.

- Mix único do OBS para Zoom e WhatsApp via VB-CABLE, preservando o nome compatível
  `Meeting Assistant - Áudio Zoom`.
- Botão de retorno do WhatsApp na tela principal, silenciado por padrão e controlado
  por sessão individual do Windows Core Audio.
- Câmera virtual nativa do Windows 11 integrada à tela principal, com tentativa de
  inicialização automática depois da conexão do OBS.
- Botão F2 renomeado para **Texto do Ano**; a câmera deixou de ser uma ferramenta
  escondida em Ajustes.
- Pacote PyInstaller preparado para incluir `pycaw` no executável Windows.
- `scripts/run.ps1` executa o codigo Python atualizado da pasta `src`, prepara
  `.venv` e atualiza dependencias quando necessario; nao abre um app congelado em cache.
- Download/instalacao nativa isolada em `ensure-video-native.ps1`; reutiliza camera
  instalada e permite atualizar DLLs/host com `-Refresh` ou fornecer pacote local.
- Workflow de video prepara apenas dependencias C++ em `native-latest`; a geracao
  do executavel/instalador principal permanece reservada para a distribuicao final.
- Suíte automatizada: 233 testes aprovados; os novos controles de audio/interface
  aguardam o ensaio fisico desta atualizacao.

## Não lançado — Windows 11 e vídeo revisão 3 — 30/09/2026

- Windows 11 x64 passa a ser requisito do app e do instalador.
- Retiradas as alternativas DirectShow Compat, NDI e driver experimental Windows 10.
- Câmera nativa Media Foundation recebe Program do OBS, com identidade própria.
- Prévia contínua NV12 na tela principal e nos ajustes; sem screenshots JPEG ou
  conversão QImage/QPixmap por quadro. Canais independentes para prévia e câmera.
- Uma conexão persistente compartilhada entre as prévias; descarte de quadros atrasados.
- Câmera permanece ativa ao fechar ajustes, para permitir operar cenas na tela principal.
- Retomada após reinício OBS, desligamento explícito e diagnóstico revisão 3.
- Pacote de desenvolvimento inclui app portátil com Python e bibliotecas.
- Núcleo congelado JWL/Zoom preservado. Compatibilidade WhatsApp e fluidez no hardware
  aguardam confirmação do operador; compilação não substitui esse ensaio.

As entradas históricas abaixo descrevem tentativas anteriores, algumas já removidas.

## Não lançado — câmera de compatibilidade, 27/09/2026

- Módulo DirectShow separado para Windows 10 2004+/11 x64, identidade Meeting Assistant Compat.
- Mesma ponte Program OBS; saída NV12/I420/YUY2 720p30 e preto sem envio autorizado.
- Seleção Automático/Moderno/Compatibilidade na tela experimental; um consumidor por vez.
- Instalar, verificar e remover Compat separadamente, com SHA256 e verificador COM.
- Testes de formatos, ciclo de vida e controles; recepção WhatsApp depende de ensaio físico.
- Fontes correspondentes e licença libdshowcapture incluídas no pacote.

## Não lançado — instalador de vídeo / PowerShell 5.1, 27/09/2026

- Corrigida enumeração do manifesto JSON que podia causar falso erro de SHA256 no Windows PowerShell 5.1.
- Modo `-VerifyOnly` verifica integridade sem instalar nem exigir administrador.
- Build verifica pacote válido e rejeição de corrupção, duplicidade e arquivos ausentes em PowerShell 5.1 e 7.

## Não lançado — fluidez e diagnóstico de vídeo, 27/09/2026

- Cadência da ponte baseada no timestamp OBS; elimina limitador de 32 ms em relógio de baixa resolução.
- Prévia com alvo de 30 fps, conversão fora da interface, sem fila de quadros atrasados.
- Diagnóstico diferencia FPS da ponte e da prévia, contabiliza erros e limpa estado obsoleto.
- Parada durante leitura é enfileirada; reconexão não inicia o envio automaticamente.
- Provedor Windows 11 usa cadência monotônica; requer validação física no WhatsApp.
- Pacote inclui revisão/commit e verifica hashes antes de instalar os binários.
- Testes nativos de 24/29,97/30/60 fps, pausa e reinício do timestamp.
- Operador validou troca de cenas e parar/reiniciar na versão anterior; fluidez corrigida aguardando reteste.

## Não lançado — câmera própria, 27/09/2026

- Plugin separado de saída Program OBS em NV12 720p e transporte local com timeout.
- Tela experimental com prévia, diagnóstico copiável e bloqueio da câmera própria no Windows 10.
- Provedor Windows 11 baseado no exemplo MIT Microsoft, com CLSID próprio e câmera de sessão.
- Build nativo reproduzível em commits fixos; scripts explícitos de instalação e remoção.
- Núcleo de telas preservado; ensaio Windows 11/WhatsApp e distribuição final ainda pendentes.

## 0.5.0 — primeira release instalável — 21/09/2026

### Entrega

- Primeira distribuição Windows empacotada, com runtime Python e bibliotecas Python incluídos.
- Instalador por usuário usando Inno Setup.
- Build oficial no GitHub Actions com PyInstaller e checksum SHA-256.
- README reorganizado com visão geral, instalação e operação para novos usuários.
- Guia dedicado de instalação sem Python.

### Áudio

- Preparação de fontes de microfone e captura por aplicativo no OBS.
- Rota operacional documentada: OBS → monitoramento → VB-CABLE → Zoom.
- Validação manual registrada: JWL → OBS → VB-CABLE → Zoom funciona no ambiente de teste.
- Captura por processo continua com limitações específicas por aplicativo; JWL pode exigir método alternativo em algumas máquinas.

### Núcleo preservado

- Mantida a referência validada de 21/09/2026 para JWL ↔ Zoom ↔ Salão.
- Mantido o checkpoint original e o teste de integridade do núcleo visual.

### Limitações conhecidas

- OBS Studio, Zoom, JW Library e VB-CABLE são dependências externas.
- O instalador não instala drivers de terceiros automaticamente.
- A configuração de CABLE Input/CABLE Output e o teste de escuta continuam sendo etapas explícitas.
- Câmera IP, áudio e instalador precisam de ensaio físico em uma máquina limpa antes de serem considerados certificados para uso em reunião.

## Não lançado — desenvolvimento após 21/09/2026

Consulte o histórico anterior desta versão no Git para detalhes de implementação, testes e telemetria.
