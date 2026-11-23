

import random
import unicodedata


# ============================================================
# ARCANA — BANCO DE DADOS DO TAROT RIDER-WAITE
# 22 Arcanos Maiores + 56 Arcanos Menores
# ============================================================

CARTAS = [

    # ========================================================
    # ARCANOS MAIORES
    # ========================================================

    {
        "numero": 0,
        "nome": "O Louco",
        "naipe": "Arcano Maior",
        "keywords": ["liberdade", "início", "espontaneidade", "aventura"],
        "normal": (
            "O Louco representa o começo de uma jornada, a liberdade de explorar "
            "o desconhecido e a coragem de seguir um caminho ainda não percorrido. "
            "Esta carta simboliza espontaneidade, curiosidade e confiança nas "
            "possibilidades da vida. Pode indicar uma oportunidade inesperada, "
            "uma mudança de direção ou o desejo de abandonar antigas limitações. "
            "É um convite para experimentar o novo, mantendo a mente aberta e "
            "aceitando que nem todas as respostas precisam estar disponíveis "
            "antes de dar o primeiro passo."
        ),
        "invertida": (
            "Invertido, O Louco representa imprudência, falta de planejamento e "
            "dificuldade em reconhecer as consequências das próprias escolhas. "
            "Pode indicar que o desejo de liberdade está se transformando em "
            "irresponsabilidade ou que o medo do desconhecido está impedindo "
            "um novo começo. Também alerta para decisões impulsivas, promessas "
            "precipitadas e oportunidades que precisam ser avaliadas com mais "
            "cuidado. É necessário encontrar equilíbrio entre coragem e prudência."
        ),
        "imagem": "o_louco.jpg"
    },

    {
        "numero": 1,
        "nome": "O Mago",
        "naipe": "Arcano Maior",
        "keywords": ["habilidade", "manifestação", "iniciativa", "criatividade"],
        "normal": (
            "O Mago simboliza capacidade, inteligência e domínio das ferramentas "
            "necessárias para transformar ideias em realidade. Representa o "
            "momento de utilizar talentos, conhecimentos e recursos disponíveis "
            "para alcançar um objetivo. Esta carta fala sobre iniciativa, "
            "autoconfiança e poder de comunicação. Também sugere que existe "
            "potencial para começar algo importante, desde que a intenção seja "
            "acompanhada de ação consciente. O Mago lembra que muitas vezes os "
            "recursos necessários já estão ao alcance."
        ),
        "invertida": (
            "Invertido, O Mago pode representar manipulação, insegurança e "
            "habilidades utilizadas de maneira inadequada. Existe a possibilidade "
            "de desperdício de potencial, falta de foco ou dificuldade em "
            "transformar planos em resultados. Também pode alertar sobre pessoas "
            "que utilizam palavras convincentes para esconder intenções duvidosas. "
            "A carta aconselha honestidade, responsabilidade e uma avaliação "
            "realista das próprias capacidades."
        ),
        "imagem": "o_mago.jpg"
    },

    {
        "numero": 2,
        "nome": "A Sacerdotisa",
        "naipe": "Arcano Maior",
        "keywords": ["intuição", "mistério", "sabedoria", "subconsciente"],
        "normal": (
            "A Sacerdotisa representa conhecimento interior, silêncio e percepção "
            "além das aparências. Sua presença sugere que nem todas as respostas "
            "estão disponíveis imediatamente e que observar pode ser mais "
            "importante do que agir. Esta carta está relacionada à intuição, "
            "aos segredos, aos sonhos e à sabedoria adquirida pela reflexão. "
            "Ela aconselha paciência, discrição e confiança na própria percepção, "
            "especialmente diante de situações que ainda não estão completamente "
            "esclarecidas."
        ),
        "invertida": (
            "Invertida, A Sacerdotisa pode indicar intuição ignorada, segredos "
            "revelados ou confusão interior. Existe a possibilidade de informações "
            "importantes estarem sendo escondidas ou de sentimentos estarem "
            "sendo reprimidos. Também pode representar excesso de isolamento, "
            "desconfiança ou dificuldade em compreender a própria voz interior. "
            "É importante distinguir intuição de medo e procurar clareza antes "
            "de tirar conclusões."
        ),
        "imagem": "a_sacerdotisa.jpg"
    },

    {
        "numero": 3,
        "nome": "A Imperatriz",
        "naipe": "Arcano Maior",
        "keywords": ["fertilidade", "abundância", "criatividade", "acolhimento"],
        "normal": (
            "A Imperatriz simboliza crescimento, fertilidade, beleza e abundância. "
            "Representa a capacidade de cultivar projetos, relacionamentos e "
            "ideias até que alcancem seu potencial. Está associada ao cuidado, "
            "à sensibilidade e à conexão com a natureza. No campo afetivo, "
            "pode indicar carinho, proximidade e relações que oferecem segurança. "
            "No trabalho, sugere criatividade e desenvolvimento. É uma carta "
            "que convida a valorizar aquilo que está florescendo na vida."
        ),
        "invertida": (
            "Invertida, A Imperatriz pode indicar negligência das próprias "
            "necessidades, dependência emocional ou dificuldade em permitir "
            "que algo cresça naturalmente. Também pode representar excesso de "
            "controle, ciúmes ou dedicação exagerada aos outros em detrimento "
            "de si mesmo. Projetos podem estar enfrentando bloqueios criativos. "
            "A carta aconselha recuperar o equilíbrio entre oferecer cuidado "
            "e reconhecer a importância do próprio bem-estar."
        ),
        "imagem": "a_imperatriz.jpg"
    },

    {
        "numero": 4,
        "nome": "O Imperador",
        "naipe": "Arcano Maior",
        "keywords": ["autoridade", "estrutura", "disciplina", "estabilidade"],
        "normal": (
            "O Imperador representa organização, responsabilidade e capacidade "
            "de estabelecer limites. Simboliza uma estrutura sólida construída "
            "com disciplina, planejamento e perseverança. Pode indicar "
            "liderança, estabilidade financeira ou a presença de alguém que "
            "oferece orientação e segurança. Também sugere a necessidade de "
            "assumir o controle das próprias decisões e construir bases "
            "confiáveis para o futuro. Sua mensagem é que a estabilidade "
            "depende de atitudes consistentes."
        ),
        "invertida": (
            "Invertido, O Imperador representa autoritarismo, rigidez e "
            "necessidade excessiva de controle. Pode indicar dificuldade em "
            "aceitar opiniões diferentes, resistência a mudanças ou abuso "
            "de autoridade. Em outros contextos, revela falta de disciplina "
            "e ausência de uma estrutura necessária para avançar. A carta "
            "aconselha encontrar equilíbrio entre liderança e flexibilidade, "
            "sem permitir que o medo determine todas as decisões."
        ),
        "imagem": "o_imperador.jpg"
    },

    {
        "numero": 5,
        "nome": "O Hierofante",
        "naipe": "Arcano Maior",
        "keywords": ["tradição", "ensinamento", "espiritualidade", "valores"],
        "normal": (
            "O Hierofante representa tradição, aprendizado e busca por "
            "orientação. Está relacionado a instituições, crenças, professores "
            "e conhecimentos transmitidos entre gerações. Pode indicar a "
            "necessidade de seguir um método, procurar aconselhamento ou "
            "aprofundar valores pessoais. No campo espiritual, sugere "
            "reflexão sobre aquilo em que se acredita. Também pode representar "
            "compromissos formais e relações construídas sobre princípios "
            "compartilhados."
        ),
        "invertida": (
            "Invertido, O Hierofante representa questionamento de tradições, "
            "rebeldia e necessidade de construir uma identidade independente. "
            "Pode indicar conflitos com instituições ou regras que já não "
            "fazem sentido. Também alerta para dogmatismo, ensinamentos "
            "limitantes e obediência sem reflexão. A carta convida a examinar "
            "as próprias crenças e decidir quais valores realmente merecem "
            "ser preservados."
        ),
        "imagem": "o_hierofante.jpg"
    },

    {
        "numero": 6,
        "nome": "Os Enamorados",
        "naipe": "Arcano Maior",
        "keywords": ["amor", "escolhas", "união", "harmonia"],
        "normal": (
            "Os Enamorados representam conexão, afinidade e escolhas realizadas "
            "com o coração e a consciência. No campo afetivo, podem simbolizar "
            "um relacionamento significativo, atração mútua e construção de "
            "intimidade. Entretanto, a carta também fala sobre decisões "
            "importantes e alinhamento entre desejos e valores. Seu significado "
            "vai além do romance: trata da responsabilidade de escolher aquilo "
            "que realmente representa quem somos."
        ),
        "invertida": (
            "Invertida, Os Enamorados podem indicar conflitos afetivos, "
            "desentendimentos e dificuldade em tomar decisões importantes. "
            "Pode existir desequilíbrio entre duas pessoas, expectativas "
            "incompatíveis ou falta de honestidade emocional. Também pode "
            "representar escolhas feitas por pressão externa, insegurança "
            "ou medo de ficar sozinho. A carta aconselha diálogo, sinceridade "
            "e respeito pelos próprios valores."
        ),
        "imagem": "os_enamorados.jpg"
    },

    {
        "numero": 7,
        "nome": "O Carro",
        "naipe": "Arcano Maior",
        "keywords": ["determinação", "vitória", "movimento", "autocontrole"],
        "normal": (
            "O Carro simboliza conquista através da determinação e do controle "
            "das próprias forças. Representa movimento, progresso e capacidade "
            "de superar obstáculos sem abandonar o objetivo. Pode indicar "
            "uma viagem, mudança importante ou avanço em projetos pessoais. "
            "Sua mensagem é que a vitória exige direção, disciplina e equilíbrio "
            "entre forças diferentes. É o momento de assumir as rédeas e "
            "avançar com confiança."
        ),
        "invertida": (
            "Invertido, O Carro representa falta de direção, impulsividade "
            "e dificuldade em controlar situações complexas. Os objetivos "
            "podem estar sendo prejudicados por pressa, conflitos internos "
            "ou ausência de planejamento. Também pode indicar a sensação "
            "de estar avançando sem saber exatamente para onde. A carta "
            "aconselha reorganizar prioridades e recuperar o controle "
            "antes de continuar a jornada."
        ),
        "imagem": "o_carro.jpg"
    },

    {
        "numero": 8,
        "nome": "A Força",
        "naipe": "Arcano Maior",
        "keywords": ["coragem", "paciência", "resiliência", "compaixão"],
        "normal": (
            "A Força representa coragem interior, domínio emocional e "
            "capacidade de enfrentar dificuldades com serenidade. Sua "
            "simbologia demonstra que a verdadeira força não depende "
            "apenas de imposição, mas também de paciência e compreensão. "
            "Pode indicar superação de desafios, confiança pessoal e "
            "maturidade diante de situações difíceis. É um convite para "
            "agir com firmeza sem abandonar a sensibilidade."
        ),
        "invertida": (
            "Invertida, A Força pode indicar insegurança, esgotamento "
            "emocional ou dificuldade em controlar impulsos. Também "
            "representa momentos em que a autoconfiança está enfraquecida "
            "e pequenos obstáculos parecem maiores do que realmente são. "
            "Pode existir excesso de autocrítica ou tentativa de controlar "
            "tudo pela força. A carta recomenda paciência consigo mesmo "
            "e recuperação do equilíbrio interior."
        ),
        "imagem": "a_forca.jpg"
    },

    {
        "numero": 9,
        "nome": "O Eremita",
        "naipe": "Arcano Maior",
        "keywords": ["introspecção", "solidão", "sabedoria", "reflexão"],
        "normal": (
            "O Eremita representa a busca por respostas através do silêncio "
            "e da introspecção. Simboliza uma fase de reflexão, aprendizado "
            "e afastamento temporário das distrações externas. Pode indicar "
            "a necessidade de compreender melhor os próprios sentimentos "
            "ou procurar orientação em experiências passadas. Sua lanterna "
            "representa a luz da consciência em meio à incerteza. A carta "
            "ensina que algumas descobertas exigem tempo e tranquilidade."
        ),
        "invertida": (
            "Invertido, O Eremita pode representar isolamento excessivo, "
            "distanciamento emocional e dificuldade em aceitar ajuda. "
            "A necessidade de reflexão pode estar se transformando em "
            "solidão improdutiva. Também pode indicar medo de enfrentar "
            "o mundo exterior ou resistência em compartilhar experiências. "
            "A carta aconselha encontrar equilíbrio entre momentos de "
            "recolhimento e a importância de manter conexões significativas."
        ),
        "imagem": "o_eremita.jpg"
    },

    {
        "numero": 10,
        "nome": "A Roda da Fortuna",
        "naipe": "Arcano Maior",
        "keywords": ["destino", "mudança", "ciclos", "oportunidade"],
        "normal": (
            "A Roda da Fortuna simboliza os ciclos da existência e as "
            "transformações inevitáveis da vida. Representa mudanças de "
            "circunstâncias, oportunidades inesperadas e acontecimentos "
            "que podem alterar uma trajetória. Pode indicar uma fase de "
            "movimento favorável ou o encerramento de um ciclo antigo. "
            "Sua mensagem é que nada permanece exatamente igual e que "
            "a capacidade de adaptação é essencial para acompanhar "
            "as transformações."
        ),
        "invertida": (
            "Invertida, A Roda da Fortuna pode indicar resistência "
            "às mudanças, atrasos e repetição de situações desgastantes. "
            "Pode existir a sensação de perder o controle sobre os "
            "acontecimentos ou enfrentar circunstâncias desfavoráveis. "
            "A carta também sugere observar padrões que continuam "
            "se repetindo. Em vez de tentar controlar tudo, é necessário "
            "identificar o que pode ser modificado nas próprias atitudes."
        ),
        "imagem": "a_roda_da_fortuna.jpg"
    },

    {
        "numero": 11,
        "nome": "A Justiça",
        "naipe": "Arcano Maior",
        "keywords": ["equilíbrio", "verdade", "responsabilidade", "consequências"],
        "normal": (
            "A Justiça representa honestidade, equilíbrio e responsabilidade "
            "pelas próprias escolhas. Simboliza a necessidade de avaliar "
            "situações com clareza, considerando fatos e consequências. "
            "Pode indicar decisões importantes, acordos, questões legais "
            "ou a busca por reconhecimento justo. Também lembra que toda "
            "ação produz consequências e que a integridade deve orientar "
            "as decisões, mesmo quando a verdade é difícil de aceitar."
        ),
        "invertida": (
            "Invertida, A Justiça pode representar injustiça, parcialidade "
            "ou dificuldade em reconhecer os próprios erros. Pode haver "
            "decisões precipitadas, conflitos relacionados a responsabilidades "
            "ou consequências de atitudes anteriores. Também alerta para "
            "a tendência de culpar outras pessoas sem avaliar a própria "
            "participação. A carta aconselha honestidade, análise cuidadosa "
            "e disposição para corrigir desequilíbrios."
        ),
        "imagem": "a_justica.jpg"
    },

    {
        "numero": 12,
        "nome": "O Enforcado",
        "naipe": "Arcano Maior",
        "keywords": ["sacrifício", "pausa", "perspectiva", "aceitação"],
        "normal": (
            "O Enforcado representa pausa voluntária, mudança de perspectiva "
            "e disposição para enxergar uma situação de maneira diferente. "
            "Pode indicar um período de espera em que agir imediatamente "
            "não produziria resultados positivos. A carta sugere abandonar "
            "ideias rígidas e compreender que algumas respostas aparecem "
            "quando deixamos de insistir no mesmo caminho. Seu simbolismo "
            "está relacionado à aceitação e ao aprendizado através da "
            "experiência."
        ),
        "invertida": (
            "Invertido, O Enforcado pode indicar estagnação, resistência "
            "e sacrifícios que já não possuem propósito. Existe a possibilidade "
            "de permanecer preso a uma situação por medo de mudar ou de "
            "adiar decisões importantes indefinidamente. Também pode "
            "representar esforço desperdiçado e dificuldade em enxergar "
            "alternativas. A carta aconselha avaliar o que realmente merece "
            "ser mantido e abandonar aquilo que impede o progresso."
        ),
        "imagem": "o_enforcado.jpg"
    },

    {
        "numero": 13,
        "nome": "A Morte",
        "naipe": "Arcano Maior",
        "keywords": ["transformação", "encerramento", "renascimento", "mudança"],
        "normal": (
            "A Morte representa encerramentos necessários e transformações "
            "profundas. Raramente deve ser interpretada como morte física; "
            "seu significado tradicional está relacionado ao fim de ciclos "
            "e à possibilidade de renovação. Pode indicar o encerramento "
            "de um relacionamento, hábito, fase ou maneira antiga de pensar. "
            "A carta ensina que algumas coisas precisam ser deixadas para "
            "trás para que novas possibilidades possam surgir."
        ),
        "invertida": (
            "Invertida, A Morte representa resistência à transformação, "
            "apego ao passado e dificuldade em aceitar encerramentos. "
            "Uma situação pode estar chegando ao seu limite, mas o medo "
            "de mudar impede que uma nova fase comece. Também pode "
            "indicar processos de renovação adiados. A carta aconselha "
            "reconhecer aquilo que já cumpriu seu papel e permitir "
            "que a vida siga seu movimento natural."
        ),
        "imagem": "a_morte.jpg"
    },

    {
        "numero": 14,
        "nome": "A Temperança",
        "naipe": "Arcano Maior",
        "keywords": ["harmonia", "paciência", "moderação", "cura"],
        "normal": (
            "A Temperança representa equilíbrio, integração e capacidade "
            "de encontrar um caminho intermediário. Simboliza paciência, "
            "moderação e reconstrução gradual de situações importantes. "
            "Pode indicar reconciliação, recuperação emocional e relações "
            "que se desenvolvem com respeito e compreensão. Sua mensagem "
            "é que resultados duradouros exigem tempo, cuidado e harmonia "
            "entre diferentes aspectos da vida."
        ),
        "invertida": (
            "Invertida, A Temperança pode indicar excessos, desequilíbrio "
            "e dificuldade em encontrar estabilidade. Pode existir "
            "impaciência, conflitos ou hábitos que prejudicam a harmonia. "
            "Também representa a sensação de que diferentes áreas da vida "
            "estão caminhando em direções opostas. A carta aconselha "
            "reduzir os excessos, reorganizar prioridades e recuperar "
            "a moderação."
        ),
        "imagem": "a_temperanca.jpg"
    },

    {
        "numero": 15,
        "nome": "O Diabo",
        "naipe": "Arcano Maior",
        "keywords": ["apego", "tentação", "materialismo", "dependência"],
        "normal": (
            "O Diabo representa apegos, desejos intensos e padrões que "
            "podem limitar a liberdade pessoal. Pode simbolizar dependência "
            "emocional, obsessões, materialismo ou relações marcadas por "
            "controle. A carta não significa necessariamente maldade, mas "
            "convida a reconhecer aquilo que exerce influência excessiva "
            "sobre as decisões. Seu ensinamento é compreender as próprias "
            "limitações e recuperar a autonomia."
        ),
        "invertida": (
            "Invertido, O Diabo pode representar libertação de dependências, "
            "reconhecimento de comportamentos prejudiciais e recuperação "
            "da autonomia. Também pode indicar que antigos padrões estão "
            "perdendo força. Em alguns contextos, revela a dificuldade "
            "de abandonar hábitos mesmo depois de perceber seus efeitos. "
            "A carta aconselha enfrentar a realidade com honestidade "
            "e buscar mudanças consistentes."
        ),
        "imagem": "o_diabo.jpg"
    },

    {
        "numero": 16,
        "nome": "A Torre",
        "naipe": "Arcano Maior",
        "keywords": ["ruptura", "revelação", "mudança", "despertar"],
        "normal": (
            "A Torre representa mudanças repentinas, estruturas abaladas "
            "e revelações capazes de transformar completamente uma situação. "
            "Pode indicar a descoberta de uma verdade, o fim de uma ilusão "
            "ou a necessidade de reconstruir algo sobre bases mais honestas. "
            "Embora sua energia seja intensa, a carta também oferece "
            "a possibilidade de libertação de estruturas que já não "
            "eram sustentáveis."
        ),
        "invertida": (
            "Invertida, A Torre pode indicar resistência a mudanças "
            "inevitáveis ou tentativas de evitar confrontos necessários. "
            "Também pode representar uma transformação interna que ainda "
            "não foi expressada externamente. Existe a possibilidade de "
            "manter uma estrutura instável por medo das consequências "
            "de abandoná-la. A carta aconselha reconhecer os sinais "
            "e construir mudanças de maneira consciente."
        ),
        "imagem": "a_torre.jpg"
    },

    {
        "numero": 17,
        "nome": "A Estrela",
        "naipe": "Arcano Maior",
        "keywords": ["esperança", "inspiração", "renovação", "serenidade"],
        "normal": (
            "A Estrela simboliza esperança, tranquilidade e recuperação "
            "da confiança no futuro. Representa inspiração após períodos "
            "difíceis e a possibilidade de encontrar novamente um sentido "
            "para a própria jornada. Pode indicar cura emocional, criatividade "
            "e relações baseadas em sinceridade. Sua mensagem é que mesmo "
            "depois de experiências desafiadoras existe espaço para "
            "renovação, crescimento e novas possibilidades."
        ),
        "invertida": (
            "Invertida, A Estrela pode indicar desânimo, insegurança "
            "e dificuldade em acreditar que as coisas podem melhorar. "
            "Pode existir uma sensação de desconexão com os próprios "
            "objetivos ou perda temporária de inspiração. Também alerta "
            "para expectativas irreais e necessidade de recuperar "
            "a confiança gradualmente. A carta aconselha reconhecer "
            "pequenas conquistas e reconstruir a esperança com paciência."
        ),
        "imagem": "a_estrela.jpg"
    },

    {
        "numero": 18,
        "nome": "A Lua",
        "naipe": "Arcano Maior",
        "keywords": ["mistério", "ilusões", "sonhos", "inconsciente"],
        "normal": (
            "A Lua representa o mundo dos sonhos, das emoções profundas "
            "e das situações que ainda não podem ser compreendidas "
            "completamente. Pode indicar insegurança, intuição intensa "
            "ou circunstâncias envolvidas em mistério. Também sugere "
            "que medos e expectativas podem distorcer a percepção "
            "da realidade. Sua mensagem é avançar com cautela, observar "
            "os sentimentos e procurar clareza antes de tomar decisões."
        ),
        "invertida": (
            "Invertida, A Lua pode indicar confusões sendo esclarecidas, "
            "segredos revelados ou redução de medos antigos. Entretanto, "
            "também pode representar dificuldade em distinguir realidade "
            "de imaginação e resistência em enfrentar sentimentos "
            "reprimidos. A carta aconselha verificar informações, "
            "questionar suposições e não permitir que a insegurança "
            "determine a interpretação de todos os acontecimentos."
        ),
        "imagem": "a_lua.jpg"
    },

    {
        "numero": 19,
        "nome": "O Sol",
        "naipe": "Arcano Maior",
        "keywords": ["alegria", "clareza", "sucesso", "vitalidade"],
        "normal": (
            "O Sol representa clareza, alegria e realização. Simboliza "
            "um período de confiança, reconhecimento e compreensão "
            "mais ampla da realidade. Pode indicar conquistas, relações "
            "sinceras, crescimento pessoal e momentos de felicidade. "
            "Sua energia está associada à vitalidade e à capacidade "
            "de enxergar possibilidades com otimismo. É uma carta "
            "que celebra a transparência e os resultados positivos."
        ),
        "invertida": (
            "Invertido, O Sol pode indicar felicidade temporariamente "
            "bloqueada, expectativas exageradas ou dificuldade em "
            "reconhecer conquistas. Pode existir excesso de otimismo "
            "sem planejamento ou uma sensação de que os resultados "
            "não correspondem às expectativas. A carta não elimina "
            "as possibilidades positivas, mas aconselha ajustar "
            "expectativas e valorizar os progressos existentes."
        ),
        "imagem": "o_sol.jpg"
    },

    {
        "numero": 20,
        "nome": "O Julgamento",
        "naipe": "Arcano Maior",
        "keywords": ["despertar", "renascimento", "avaliação", "chamado"],
        "normal": (
            "O Julgamento representa despertar, renovação e compreensão "
            "das experiências passadas. Simboliza um momento de avaliação "
            "em que escolhas antigas podem ser reconsideradas e novos "
            "caminhos reconhecidos. Pode indicar perdão, reconciliação "
            "ou a decisão de assumir uma nova direção. Sua mensagem "
            "é abandonar julgamentos ultrapassados e responder "
            "conscientemente às oportunidades de transformação."
        ),
        "invertida": (
            "Invertido, O Julgamento pode indicar autocrítica excessiva, "
            "medo de assumir responsabilidades ou resistência em aprender "
            "com o passado. Pode existir dificuldade em reconhecer "
            "o próprio potencial ou aceitar uma mudança necessária. "
            "Também alerta para decisões adiadas por insegurança. "
            "A carta aconselha olhar para as experiências anteriores "
            "com maturidade, sem permanecer preso à culpa."
        ),
        "imagem": "o_julgamento.jpg"
    },

    {
        "numero": 21,
        "nome": "O Mundo",
        "naipe": "Arcano Maior",
        "keywords": ["conclusão", "realização", "plenitude", "integração"],
        "normal": (
            "O Mundo representa conclusão, realização e integração "
            "de experiências. Simboliza o encerramento bem-sucedido "
            "de uma jornada e a sensação de alcançar um objetivo "
            "importante. Pode indicar reconhecimento, expansão, viagens "
            "e amadurecimento pessoal. Sua mensagem é reconhecer "
            "o caminho percorrido, valorizar as conquistas e compreender "
            "que cada encerramento também prepara o início de uma "
            "nova etapa."
        ),
        "invertida": (
            "Invertido, O Mundo pode indicar projetos inacabados, "
            "falta de conclusão e sensação de que algo importante "
            "está faltando. Pode existir dificuldade em encerrar "
            "uma etapa ou reconhecer os próprios resultados. "
            "Também representa atrasos e obstáculos na finalização "
            "de objetivos. A carta aconselha identificar pendências, "
            "reorganizar esforços e permitir que os ciclos sejam "
            "concluídos adequadamente."
        ),
        "imagem": "o_mundo.jpg"
    },


    # ========================================================
    # PAUS — ELEMENTO FOGO
    # ========================================================

    {
        "numero": 1,
        "nome": "Ás de Paus",
        "naipe": "Paus",
        "keywords": ["inspiração", "energia", "criatividade", "início"],
        "normal": (
            "O Ás de Paus representa o surgimento de uma nova energia "
            "criativa. Simboliza inspiração, entusiasmo e vontade de "
            "transformar uma ideia em realidade. Pode indicar o início "
            "de um projeto, uma oportunidade profissional ou o nascimento "
            "de uma paixão. Sua mensagem é aproveitar o impulso inicial "
            "e permitir que a criatividade encontre uma direção concreta."
        ),
        "invertida": (
            "Invertido, o Ás de Paus representa falta de motivação, "
            "bloqueios criativos e oportunidades que ainda não encontraram "
            "o momento certo. Pode indicar entusiasmo passageiro ou "
            "dificuldade em iniciar algo importante. A carta aconselha "
            "recuperar a inspiração, rever prioridades e evitar abandonar "
            "uma ideia apenas porque os primeiros resultados demoram."
        ),
        "imagem": "as_de_paus.jpg"
    },

    {
        "numero": 2,
        "nome": "Dois de Paus",
        "naipe": "Paus",
        "keywords": ["planejamento", "ambição", "possibilidades", "decisão"],
        "normal": (
            "O Dois de Paus representa planejamento e visão de futuro. "
            "Simboliza o momento de avaliar possibilidades e decidir "
            "qual direção seguir. Pode indicar planos de expansão, "
            "novos projetos ou vontade de explorar caminhos diferentes. "
            "A carta sugere que existe potencial para crescer, mas "
            "é necessário transformar ambição em decisões bem estruturadas."
        ),
        "invertida": (
            "Invertido, o Dois de Paus pode indicar medo de sair "
            "da zona de conforto, indecisão ou planejamento insuficiente. "
            "Existe a possibilidade de oportunidades serem ignoradas "
            "por insegurança. Também pode representar dificuldade em "
            "transformar grandes ideias em ações concretas. A carta "
            "aconselha estabelecer prioridades e avaliar os riscos "
            "com mais realismo."
        ),
        "imagem": "dois_de_paus.jpg"
    },

    {
        "numero": 3,
        "nome": "Três de Paus",
        "naipe": "Paus",
        "keywords": ["expansão", "progresso", "visão", "oportunidade"],
        "normal": (
            "O Três de Paus representa expansão e expectativa pelos "
            "resultados de esforços anteriores. Indica que um projeto "
            "está avançando e que novas possibilidades podem surgir. "
            "Pode simbolizar viagens, parcerias e crescimento profissional. "
            "A carta incentiva a manter uma visão ampla e confiar "
            "no desenvolvimento gradual dos planos."
        ),
        "invertida": (
            "Invertido, o Três de Paus pode indicar atrasos, expectativas "
            "frustradas e dificuldades em expandir projetos. Obstáculos "
            "externos podem exigir mudanças de estratégia. Também pode "
            "representar falta de visão ou preparação insuficiente. "
            "A carta aconselha rever os planos e compreender que "
            "algumas oportunidades exigem mais tempo para amadurecer."
        ),
        "imagem": "tres_de_paus.jpg"
    },

    {
        "numero": 4,
        "nome": "Quatro de Paus",
        "naipe": "Paus",
        "keywords": ["celebração", "harmonia", "estabilidade", "conquista"],
        "normal": (
            "O Quatro de Paus representa celebração, estabilidade "
            "e momentos de união. Pode indicar festas, encontros "
            "familiares, conquistas compartilhadas ou a construção "
            "de um ambiente seguro. No campo afetivo, simboliza "
            "harmonia e compromisso. É uma carta que convida "
            "a reconhecer as pequenas e grandes vitórias "
            "conquistadas ao lado de outras pessoas."
        ),
        "invertida": (
            "Invertido, o Quatro de Paus pode indicar instabilidade "
            "familiar, conflitos domésticos ou dificuldades em "
            "celebrar conquistas. Pode existir uma sensação de "
            "não pertencimento ou falta de segurança em determinado "
            "ambiente. Também pode representar eventos adiados. "
            "A carta aconselha fortalecer as relações e resolver "
            "questões que impedem a harmonia."
        ),
        "imagem": "quatro_de_paus.jpg"
    },

    {
        "numero": 5,
        "nome": "Cinco de Paus",
        "naipe": "Paus",
        "keywords": ["competição", "conflito", "desafio", "divergência"],
        "normal": (
            "O Cinco de Paus representa competição, divergências "
            "e disputas de interesses. Pode indicar conflitos "
            "entre pessoas, desafios profissionais ou dificuldade "
            "em encontrar um consenso. Entretanto, nem toda "
            "competição é negativa: a carta também pode simbolizar "
            "estímulo, desenvolvimento e aprendizado através "
            "de opiniões diferentes."
        ),
        "invertida": (
            "Invertido, o Cinco de Paus pode representar o desejo "
            "de evitar conflitos, o fim de disputas ou tensões "
            "que continuam escondidas. Pode indicar desgaste "
            "causado por discussões repetitivas e dificuldade "
            "em expressar opiniões. A carta aconselha procurar "
            "entendimento e escolher cuidadosamente quais "
            "conflitos realmente merecem atenção."
        ),
        "imagem": "cinco_de_paus.jpg"
    },

    {
        "numero": 6,
        "nome": "Seis de Paus",
        "naipe": "Paus",
        "keywords": ["vitória", "reconhecimento", "confiança", "sucesso"],
        "normal": (
            "O Seis de Paus simboliza vitória, reconhecimento "
            "e valorização dos esforços realizados. Pode indicar "
            "uma conquista importante, aprovação pública ou "
            "superação de um desafio. Representa confiança "
            "e satisfação com os resultados alcançados. "
            "A carta também lembra que compartilhar conquistas "
            "com humildade fortalece relações e abre novas possibilidades."
        ),
        "invertida": (
            "Invertido, o Seis de Paus pode indicar falta "
            "de reconhecimento, insegurança ou necessidade "
            "exagerada de aprovação. Uma conquista pode não "
            "estar recebendo a valorização esperada. Também "
            "pode representar orgulho excessivo ou medo "
            "do fracasso. A carta aconselha reconhecer "
            "o próprio esforço sem depender exclusivamente "
            "da opinião externa."
        ),
        "imagem": "seis_de_paus.jpg"
    },

    {
        "numero": 7,
        "nome": "Sete de Paus",
        "naipe": "Paus",
        "keywords": ["defesa", "perseverança", "coragem", "resistência"],
        "normal": (
            "O Sete de Paus representa defesa de princípios "
            "e perseverança diante de desafios. Indica "
            "a necessidade de proteger conquistas, estabelecer "
            "limites e manter firmeza diante de opiniões "
            "contrárias. Pode simbolizar uma posição difícil "
            "que exige coragem. A carta aconselha defender "
            "aquilo que realmente importa sem perder "
            "a clareza e a capacidade de ouvir."
        ),
        "invertida": (
            "Invertido, o Sete de Paus pode representar "
            "cansaço, insegurança e dificuldade em sustentar "
            "uma posição. A pessoa pode estar se sentindo "
            "pressionada por muitas exigências ou tentando "
            "defender mais coisas do que consegue administrar. "
            "Também pode indicar desistência prematura. "
            "A carta recomenda escolher prioridades e reconhecer "
            "quando é necessário descansar."
        ),
        "imagem": "sete_de_paus.jpg"
    },

    {
        "numero": 8,
        "nome": "Oito de Paus",
        "naipe": "Paus",
        "keywords": ["velocidade", "notícias", "movimento", "progresso"],
        "normal": (
            "O Oito de Paus representa movimento acelerado "
            "e acontecimentos que começam a se desenvolver "
            "rapidamente. Pode indicar notícias, mensagens, "
            "viagens ou decisões que produzem resultados "
            "em pouco tempo. É uma carta de progresso "
            "e comunicação. Seu conselho é aproveitar "
            "o momento favorável mantendo atenção "
            "para não perder oportunidades importantes."
        ),
        "invertida": (
            "Invertido, o Oito de Paus pode indicar atrasos, "
            "mensagens confusas e acontecimentos fora de ritmo. "
            "A pressa pode provocar erros ou dificultar "
            "a comunicação. Também pode representar planos "
            "interrompidos e falta de direção. A carta "
            "aconselha diminuir a velocidade, revisar "
            "informações e evitar decisões precipitadas."
        ),
        "imagem": "oito_de_paus.jpg"
    },

    {
        "numero": 9,
        "nome": "Nove de Paus",
        "naipe": "Paus",
        "keywords": ["resistência", "experiência", "proteção", "persistência"],
        "normal": (
            "O Nove de Paus representa resistência e "
            "determinação após experiências difíceis. "
            "Simboliza alguém que aprendeu com os obstáculos "
            "e continua disposto a proteger aquilo que "
            "construiu. Pode indicar cansaço acompanhado "
            "de perseverança. A carta aconselha manter "
            "a cautela sem permitir que experiências "
            "passadas impeçam completamente novos avanços."
        ),
        "invertida": (
            "Invertido, o Nove de Paus pode indicar "
            "esgotamento, desconfiança excessiva e dificuldade "
            "em continuar diante de obstáculos. Experiências "
            "anteriores podem estar influenciando negativamente "
            "a maneira de enxergar o presente. Também "
            "pode representar abandono de limites pessoais. "
            "A carta recomenda reconhecer os próprios limites "
            "e buscar apoio quando necessário."
        ),
        "imagem": "nove_de_paus.jpg"
    },

    {
        "numero": 10,
        "nome": "Dez de Paus",
        "naipe": "Paus",
        "keywords": ["responsabilidade", "sobrecarga", "esforço", "pressão"],
        "normal": (
            "O Dez de Paus representa excesso de responsabilidades "
            "e a sensação de carregar mais tarefas do que "
            "seria saudável. Pode indicar trabalho intenso, "
            "obrigações acumuladas e dificuldade em delegar. "
            "Apesar dos esforços, o objetivo pode estar "
            "próximo. A carta aconselha reorganizar responsabilidades "
            "e compreender que não é necessário resolver "
            "tudo sozinho."
        ),
        "invertida": (
            "Invertido, o Dez de Paus pode indicar "
            "libertação de responsabilidades excessivas ou "
            "dificuldade em lidar com uma sobrecarga. "
            "Pode representar o reconhecimento de que "
            "determinadas obrigações precisam ser abandonadas. "
            "Também alerta para a tendência de ignorar "
            "limites pessoais. A carta recomenda simplificar "
            "a rotina e estabelecer prioridades."
        ),
        "imagem": "dez_de_paus.jpg"
    },

    {
        "numero": 11,
        "nome": "Valete de Paus",
        "naipe": "Paus",
        "keywords": ["entusiasmo", "descoberta", "aventura", "criatividade"],
        "normal": (
            "O Valete de Paus representa curiosidade, entusiasmo "
            "e vontade de descobrir novas possibilidades. "
            "Pode indicar uma notícia inspiradora, uma ideia "
            "criativa ou o começo de uma experiência "
            "interessante. Simboliza energia jovem, iniciativa "
            "e disposição para aprender. A carta incentiva "
            "explorar talentos e transformar curiosidade "
            "em experiências concretas."
        ),
        "invertida": (
            "Invertido, o Valete de Paus pode indicar "
            "imaturidade, impulsividade e dificuldade em "
            "manter o entusiasmo inicial. Planos podem "
            "ser abandonados rapidamente ou ideias podem "
            "não receber atenção suficiente. Também pode "
            "representar notícias decepcionantes ou falta "
            "de preparação. A carta aconselha desenvolver "
            "disciplina e pensar antes de agir."
        ),
        "imagem": "valete_de_paus.jpg"
    },

    {
        "numero": 12,
        "nome": "Cavaleiro de Paus",
        "naipe": "Paus",
        "keywords": ["ação", "aventura", "paixão", "ousadia"],
        "normal": (
            "O Cavaleiro de Paus representa iniciativa, "
            "coragem e energia para perseguir objetivos. "
            "É uma carta de movimento, aventura e "
            "determinação. Pode indicar viagens, mudanças "
            "repentinas ou alguém que age com grande "
            "entusiasmo. No campo afetivo, pode simbolizar "
            "atração intensa. A carta incentiva a agir "
            "com confiança, mantendo consciência das consequências."
        ),
        "invertida": (
            "Invertido, o Cavaleiro de Paus pode indicar "
            "impulsividade, instabilidade e entusiasmo "
            "sem continuidade. Existe o risco de assumir "
            "compromissos sem considerar as dificuldades "
            "envolvidas. Também pode representar irritação "
            "e mudanças constantes de direção. A carta "
            "aconselha controlar a pressa e transformar "
            "energia em atitudes consistentes."
        ),
        "imagem": "cavaleiro_de_paus.jpg"
    },

    {
        "numero": 13,
        "nome": "Rainha de Paus",
        "naipe": "Paus",
        "keywords": ["carisma", "confiança", "independência", "magnetismo"],
        "normal": (
            "A Rainha de Paus simboliza confiança, carisma "
            "e independência. Representa alguém que conhece "
            "seu potencial e utiliza sua criatividade para "
            "inspirar outras pessoas. Pode indicar liderança, "
            "magnetismo pessoal e capacidade de enfrentar "
            "desafios com entusiasmo. No campo afetivo, "
            "sugere uma personalidade calorosa e segura. "
            "A carta incentiva autenticidade e autoconfiança."
        ),
        "invertida": (
            "Invertida, a Rainha de Paus pode indicar "
            "insegurança escondida atrás de uma postura "
            "confiante, ciúmes ou necessidade de reconhecimento. "
            "Também pode representar comportamento dominador "
            "ou dificuldade em compartilhar atenção. "
            "A carta aconselha recuperar a confiança "
            "sem depender de comparações e cultivar "
            "relações baseadas em respeito."
        ),
        "imagem": "rainha_de_paus.jpg"
    },

    {
        "numero": 14,
        "nome": "Rei de Paus",
        "naipe": "Paus",
        "keywords": ["liderança", "visão", "ambição", "determinação"],
        "normal": (
            "O Rei de Paus representa liderança visionária, "
            "ambição e capacidade de transformar ideias "
            "em projetos concretos. Simboliza uma personalidade "
            "determinada, criativa e disposta a assumir "
            "responsabilidades. Pode indicar sucesso profissional, "
            "iniciativa empresarial ou influência positiva "
            "sobre outras pessoas. A carta aconselha "
            "agir com confiança e utilizar a liderança "
            "de maneira construtiva."
        ),
        "invertida": (
            "Invertido, o Rei de Paus pode representar "
            "autoritarismo, arrogância e ambição sem responsabilidade. "
            "Pode indicar alguém que deseja controlar "
            "todas as decisões ou projetos conduzidos "
            "com excesso de confiança. Também pode "
            "simbolizar falta de direção e dificuldade "
            "em inspirar outras pessoas. A carta "
            "recomenda humildade e planejamento."
        ),
        "imagem": "rei_de_paus.jpg"
    },


    # ========================================================
    # COPAS — ELEMENTO ÁGUA
    # ========================================================

    {
        "numero": 1,
        "nome": "Ás de Copas",
        "naipe": "Copas",
        "keywords": ["amor", "sentimentos", "renovação", "sensibilidade"],
        "normal": (
            "O Ás de Copas representa o nascimento de "
            "sentimentos e a abertura para experiências "
            "emocionais significativas. Pode indicar um "
            "novo relacionamento, reconciliação, amizade "
            "profunda ou renovação interior. Simboliza "
            "generosidade, compaixão e disponibilidade "
            "para amar. A carta sugere permitir que "
            "as emoções sejam reconhecidas e expressadas "
            "com sinceridade."
        ),
        "invertida": (
            "Invertido, o Ás de Copas pode indicar "
            "sentimentos reprimidos, bloqueios emocionais "
            "ou dificuldade em demonstrar afeto. "
            "Pode existir uma decepção recente ou "
            "uma necessidade de cuidar melhor da "
            "própria vida emocional. A carta aconselha "
            "reconhecer os sentimentos sem permitir "
            "que experiências anteriores impeçam "
            "novas conexões."
        ),
        "imagem": "as_de_copas.jpg"
    },

    {
        "numero": 2,
        "nome": "Dois de Copas",
        "naipe": "Copas",
        "keywords": ["parceria", "amor", "reciprocidade", "união"],
        "normal": (
            "O Dois de Copas simboliza conexão emocional, "
            "reciprocidade e aproximação entre duas pessoas. "
            "Pode representar um relacionamento amoroso, "
            "amizade importante ou parceria baseada em "
            "respeito. Indica compreensão mútua e disposição "
            "para construir algo em conjunto. Sua mensagem "
            "é valorizar relações nas quais existe "
            "equilíbrio entre dar e receber."
        ),
        "invertida": (
            "Invertido, o Dois de Copas pode indicar "
            "desentendimentos, sentimentos desequilibrados "
            "ou dificuldade de comunicação entre duas "
            "pessoas. Pode existir afastamento emocional, "
            "expectativas incompatíveis ou falta de "
            "reciprocidade. A carta aconselha diálogo "
            "honesto e avaliação cuidadosa sobre "
            "o que cada pessoa realmente deseja."
        ),
        "imagem": "dois_de_copas.jpg"
    },

    {
        "numero": 3,
        "nome": "Três de Copas",
        "naipe": "Copas",
        "keywords": ["amizade", "celebração", "comunidade", "alegria"],
        "normal": (
            "O Três de Copas representa amizade, "
            "celebração e felicidade compartilhada. "
            "Pode indicar encontros agradáveis, "
            "reuniões, conquistas coletivas e "
            "fortalecimento de vínculos sociais. "
            "Simboliza apoio emocional e a importância "
            "de compartilhar bons momentos com "
            "pessoas queridas. A carta incentiva "
            "valorizar a comunidade e as conexões."
        ),
        "invertida": (
            "Invertido, o Três de Copas pode indicar "
            "excessos sociais, fofocas, conflitos "
            "entre amigos ou sensação de exclusão. "
            "Pode existir dificuldade em encontrar "
            "equilíbrio entre vida social e "
            "responsabilidades pessoais. Também "
            "pode representar relações superficiais. "
            "A carta aconselha avaliar a qualidade "
            "das conexões mantidas."
        ),
        "imagem": "tres_de_copas.jpg"
    },

    {
        "numero": 4,
        "nome": "Quatro de Copas",
        "naipe": "Copas",
        "keywords": ["apatia", "insatisfação", "introspecção", "oportunidade"],
        "normal": (
            "O Quatro de Copas representa insatisfação, "
            "desinteresse e necessidade de reflexão "
            "emocional. Pode indicar que algo está "
            "sendo oferecido, mas não está recebendo "
            "atenção por causa de preocupações internas. "
            "A carta sugere observar oportunidades "
            "que talvez estejam sendo ignoradas "
            "e compreender a origem de uma sensação "
            "de vazio ou descontentamento."
        ),
        "invertida": (
            "Invertido, o Quatro de Copas pode indicar "
            "recuperação do interesse pela vida, "
            "abertura para oportunidades e vontade "
            "de sair da estagnação emocional. "
            "Também pode representar inquietação "
            "e decisões tomadas por impaciência. "
            "A carta aconselha reconhecer novas "
            "possibilidades sem abandonar a reflexão."
        ),
        "imagem": "quatro_de_copas.jpg"
    },

    {
        "numero": 5,
        "nome": "Cinco de Copas",
        "naipe": "Copas",
        "keywords": ["perda", "arrependimento", "tristeza", "aceitação"],
        "normal": (
            "O Cinco de Copas representa decepção, "
            "arrependimento e dificuldade em aceitar "
            "uma perda. A imagem tradicional mostra "
            "a atenção voltada para aquilo que "
            "foi derramado, enquanto outras copas "
            "permanecem de pé. Seu significado "
            "é reconhecer a dor sem ignorar "
            "as possibilidades que continuam "
            "existindo. A carta fala sobre "
            "aceitação e reconstrução emocional."
        ),
        "invertida": (
            "Invertido, o Cinco de Copas pode "
            "representar recuperação emocional, "
            "perdão e disposição para deixar "
            "o passado para trás. Pode indicar "
            "que uma pessoa está começando "
            "a reconhecer oportunidades depois "
            "de uma decepção. Também pode "
            "sugerir dificuldade em abandonar "
            "ressentimentos. A carta aconselha "
            "permitir que a experiência se "
            "transforme em aprendizado."
        ),
        "imagem": "cinco_de_copas.jpg"
    },

    {
        "numero": 6,
        "nome": "Seis de Copas",
        "naipe": "Copas",
        "keywords": ["nostalgia", "memórias", "infância", "reencontro"],
        "normal": (
            "O Seis de Copas representa lembranças, "
            "nostalgia e conexões com o passado. "
            "Pode indicar reencontros, amizades "
            "antigas ou sentimentos relacionados "
            "a experiências anteriores. Também "
            "simboliza inocência, gentileza "
            "e simplicidade emocional. A carta "
            "convida a valorizar boas memórias "
            "sem deixar que elas impeçam "
            "o desenvolvimento no presente."
        ),
        "invertida": (
            "Invertido, o Seis de Copas pode "
            "indicar apego excessivo ao passado, "
            "dificuldade em amadurecer ou "
            "idealização de antigas experiências. "
            "Pode existir necessidade de abandonar "
            "expectativas ultrapassadas e aceitar "
            "que as pessoas mudam. A carta "
            "aconselha aproveitar os aprendizados "
            "das lembranças sem permanecer "
            "preso a elas."
        ),
        "imagem": "seis_de_copas.jpg"
    },

    {
        "numero": 7,
        "nome": "Sete de Copas",
        "naipe": "Copas",
        "keywords": ["fantasia", "escolhas", "ilusão", "imaginação"],
        "normal": (
            "O Sete de Copas representa muitas "
            "possibilidades, sonhos e desejos. "
            "Pode indicar um momento de escolhas "
            "em que diferentes caminhos parecem "
            "igualmente atraentes. Entretanto, "
            "nem todas as oportunidades são "
            "realistas. A carta aconselha "
            "distinguir expectativas de fatos "
            "e transformar imaginação em "
            "objetivos possíveis."
        ),
        "invertida": (
            "Invertido, o Sete de Copas pode "
            "indicar clareza após um período "
            "de confusão e capacidade de "
            "concentrar esforços em uma "
            "direção. Também pode representar "
            "decisões apressadas ou desilusões "
            "com expectativas irreais. A carta "
            "aconselha escolher com consciência "
            "e evitar promessas que não "
            "possuem sustentação."
        ),
        "imagem": "sete_de_copas.jpg"
    },

    {
        "numero": 8,
        "nome": "Oito de Copas",
        "naipe": "Copas",
        "keywords": ["desapego", "busca", "mudança", "amadurecimento"],
        "normal": (
            "O Oito de Copas representa a decisão "
            "de abandonar algo que já não "
            "oferece satisfação emocional. "
            "Pode indicar afastamento, mudança "
            "de direção ou busca por um "
            "sentido mais profundo. Não significa "
            "necessariamente fracasso, mas "
            "reconhecimento de que algumas "
            "situações chegaram ao limite "
            "do que poderiam oferecer."
        ),
        "invertida": (
            "Invertido, o Oito de Copas pode "
            "indicar medo de partir, apego "
            "a situações insatisfatórias ou "
            "dificuldade em decidir o próximo "
            "passo. Também pode representar "
            "o retorno a algo que havia "
            "sido abandonado. A carta "
            "aconselha compreender as razões "
            "por trás da permanência ou "
            "do retorno."
        ),
        "imagem": "oito_de_copas.jpg"
    },

    {
        "numero": 9,
        "nome": "Nove de Copas",
        "naipe": "Copas",
        "keywords": ["satisfação", "desejo", "prazer", "realização"],
        "normal": (
            "O Nove de Copas é tradicionalmente "
            "conhecido como a carta dos desejos "
            "realizados. Representa satisfação "
            "pessoal, prazer e reconhecimento "
            "das próprias conquistas. Pode "
            "indicar uma fase agradável, "
            "realização emocional e confiança "
            "na vida. A carta incentiva "
            "aproveitar os resultados alcançados "
            "e cultivar gratidão."
        ),
        "invertida": (
            "Invertido, o Nove de Copas pode "
            "indicar insatisfação, desejos "
            "superficiais ou expectativas "
            "que não produziram a felicidade "
            "esperada. Também pode representar "
            "excessos e dependência de "
            "gratificações imediatas. A carta "
            "aconselha compreender o que "
            "realmente proporciona satisfação "
            "duradoura."
        ),
        "imagem": "nove_de_copas.jpg"
    },

    {
        "numero": 10,
        "nome": "Dez de Copas",
        "naipe": "Copas",
        "keywords": ["felicidade", "família", "harmonia", "plenitude"],
        "normal": (
            "O Dez de Copas representa felicidade "
            "compartilhada, harmonia familiar "
            "e realização emocional. Simboliza "
            "relações baseadas em carinho, "
            "confiança e apoio mútuo. Pode "
            "indicar uma fase de estabilidade "
            "afetiva e sensação de pertencimento. "
            "Sua mensagem é valorizar os vínculos "
            "que contribuem para uma vida "
            "emocionalmente significativa."
        ),
        "invertida": (
            "Invertido, o Dez de Copas pode "
            "indicar conflitos familiares, "
            "expectativas irreais sobre "
            "relacionamentos ou dificuldades "
            "em encontrar harmonia. Pode "
            "existir uma diferença entre "
            "a aparência de felicidade "
            "e os sentimentos reais. "
            "A carta aconselha sinceridade, "
            "diálogo e respeito pelas "
            "individualidades."
        ),
        "imagem": "dez_de_copas.jpg"
    },

    {
        "numero": 11,
        "nome": "Valete de Copas",
        "naipe": "Copas",
        "keywords": ["sensibilidade", "romance", "imaginação", "mensagem"],
        "normal": (
            "O Valete de Copas representa "
            "sensibilidade, imaginação e "
            "abertura para novas experiências "
            "afetivas. Pode indicar uma "
            "mensagem carinhosa, uma declaração "
            "ou o início de sentimentos "
            "significativos. Também simboliza "
            "criatividade e capacidade de "
            "expressar emoções de maneira "
            "espontânea. A carta incentiva "
            "a acolher a sensibilidade."
        ),
        "invertida": (
            "Invertido, o Valete de Copas "
            "pode indicar imaturidade emocional, "
            "fantasias excessivas e dificuldade "
            "em expressar sentimentos. Pode "
            "representar mensagens confusas "
            "ou expectativas românticas "
            "pouco realistas. A carta "
            "aconselha desenvolver maturidade "
            "emocional e distinguir desejos "
            "de acontecimentos concretos."
        ),
        "imagem": "valete_de_copas.jpg"
    },

    {
        "numero": 12,
        "nome": "Cavaleiro de Copas",
        "naipe": "Copas",
        "keywords": ["romance", "idealismo", "convite", "sensibilidade"],
        "normal": (
            "O Cavaleiro de Copas representa "
            "romantismo, gentileza e busca "
            "por experiências emocionalmente "
            "significativas. Pode indicar "
            "um convite, uma declaração "
            "ou alguém que demonstra "
            "sentimentos com delicadeza. "
            "Também está associado à "
            "criatividade e à idealização. "
            "A carta incentiva seguir "
            "o coração sem abandonar "
            "o bom senso."
        ),
        "invertida": (
            "Invertido, o Cavaleiro de Copas "
            "pode indicar idealização excessiva, "
            "instabilidade afetiva ou promessas "
            "que não são acompanhadas "
            "por atitudes. Pode representar "
            "decepções românticas e dificuldade "
            "em lidar com emoções. "
            "A carta aconselha observar "
            "comportamentos concretos e "
            "não apenas palavras bonitas."
        ),
        "imagem": "cavaleiro_de_copas.jpg"
    },

    {
        "numero": 13,
        "nome": "Rainha de Copas",
        "naipe": "Copas",
        "keywords": ["empatia", "intuição", "acolhimento", "compaixão"],
        "normal": (
            "A Rainha de Copas representa "
            "empatia, sensibilidade e profunda "
            "compreensão emocional. Simboliza "
            "uma personalidade acolhedora, "
            "intuitiva e capaz de oferecer "
            "apoio sem julgamentos. Pode "
            "indicar maturidade afetiva "
            "e percepção aguçada dos "
            "sentimentos. A carta aconselha "
            "escutar a intuição e cultivar "
            "compaixão sem esquecer "
            "os próprios limites."
        ),
        "invertida": (
            "Invertida, a Rainha de Copas "
            "pode indicar sobrecarga emocional, "
            "dependência afetiva ou dificuldade "
            "em estabelecer limites. Existe "
            "a possibilidade de absorver "
            "excessivamente os problemas "
            "dos outros ou ignorar "
            "as próprias necessidades. "
            "A carta aconselha recuperar "
            "o equilíbrio entre sensibilidade "
            "e autocuidado."
        ),
        "imagem": "rainha_de_copas.jpg"
    },

    {
        "numero": 14,
        "nome": "Rei de Copas",
        "naipe": "Copas",
        "keywords": ["maturidade", "equilíbrio", "sabedoria", "compaixão"],
        "normal": (
            "O Rei de Copas representa "
            "maturidade emocional, equilíbrio "
            "e capacidade de lidar com "
            "sentimentos complexos. Simboliza "
            "alguém que compreende suas "
            "emoções sem permitir que "
            "elas dominem todas as decisões. "
            "Pode indicar aconselhamento, "
            "apoio emocional e liderança "
            "compassiva. A carta incentiva "
            "agir com sensibilidade e "
            "estabilidade."
        ),
        "invertida": (
            "Invertido, o Rei de Copas "
            "pode representar manipulação "
            "emocional, instabilidade ou "
            "dificuldade em demonstrar "
            "sentimentos de maneira saudável. "
            "Também pode indicar alguém "
            "que utiliza a sensibilidade "
            "para controlar situações. "
            "A carta aconselha reconhecer "
            "padrões emocionais e cultivar "
            "honestidade nas relações."
        ),
        "imagem": "rei_de_copas.jpg"
    },


    # ========================================================
    # ESPADAS — ELEMENTO AR
    # ========================================================

    {
        "numero": 1,
        "nome": "Ás de Espadas",
        "naipe": "Espadas",
        "keywords": ["clareza", "verdade", "inteligência", "decisão"],
        "normal": (
            "O Ás de Espadas representa clareza "
            "mental, verdade e novas ideias. "
            "Simboliza a capacidade de enxergar "
            "uma situação sem ilusões e tomar "
            "decisões fundamentadas. Pode indicar "
            "uma descoberta importante, uma "
            "conversa esclarecedora ou o início "
            "de um projeto intelectual. "
            "A carta incentiva honestidade "
            "e pensamento objetivo."
        ),
        "invertida": (
            "Invertido, o Ás de Espadas "
            "pode indicar confusão, desinformação "
            "ou dificuldade em tomar decisões. "
            "Pode existir comunicação prejudicada, "
            "ideias contraditórias ou conclusões "
            "precipitadas. A carta aconselha "
            "revisar informações, evitar "
            "suposições e procurar clareza "
            "antes de agir."
        ),
        "imagem": "as_de_espadas.jpg"
    },

    {
        "numero": 2,
        "nome": "Dois de Espadas",
        "naipe": "Espadas",
        "keywords": ["indecisão", "equilíbrio", "impasse", "escolha"],
        "normal": (
            "O Dois de Espadas representa "
            "indecisão e dificuldade em "
            "escolher entre possibilidades. "
            "Pode indicar um impasse "
            "em que informações importantes "
            "ainda não foram consideradas. "
            "A venda nos olhos da "
            "figura tradicional simboliza "
            "resistência em enxergar uma "
            "verdade. A carta aconselha "
            "buscar clareza antes de decidir."
        ),
        "invertida": (
            "Invertido, o Dois de Espadas "
            "pode indicar revelação de informações "
            "antes ignoradas ou uma decisão "
            "que não pode mais ser adiada. "
            "Também pode representar confusão "
            "mental e dificuldade em lidar "
            "com opiniões contraditórias. "
            "A carta aconselha enfrentar "
            "a realidade e abandonar "
            "a indecisão prolongada."
        ),
        "imagem": "dois_de_espadas.jpg"
    },

    {
        "numero": 3,
        "nome": "Três de Espadas",
        "naipe": "Espadas",
        "keywords": ["decepção", "tristeza", "verdade", "separação"],
        "normal": (
            "O Três de Espadas representa "
            "decepção, sofrimento emocional "
            "e verdades difíceis de aceitar. "
            "Pode indicar conflitos afetivos, "
            "desentendimentos ou a descoberta "
            "de algo doloroso. Entretanto, "
            "também simboliza a importância "
            "de reconhecer a realidade "
            "em vez de permanecer "
            "em ilusões. A carta "
            "fala sobre processamento "
            "emocional e aprendizado."
        ),
        "invertida": (
            "Invertido, o Três de Espadas "
            "pode representar recuperação "
            "emocional, perdão e libertação "
            "gradual de antigas mágoas. "
            "Também pode indicar sentimentos "
            "reprimidos que ainda precisam "
            "ser compreendidos. A carta "
            "aconselha respeitar o próprio "
            "tempo e permitir que "
            "experiências difíceis se "
            "transformem em aprendizado."
        ),
        "imagem": "tres_de_espadas.jpg"
    },

    {
        "numero": 4,
        "nome": "Quatro de Espadas",
        "naipe": "Espadas",
        "keywords": ["descanso", "recuperação", "silêncio", "reflexão"],
        "normal": (
            "O Quatro de Espadas representa "
            "descanso, pausa e recuperação "
            "mental. Pode indicar a "
            "necessidade de afastar-se "
            "temporariamente de conflitos "
            "e exigências para recuperar "
            "a clareza. Também simboliza "
            "meditação, silêncio e "
            "planejamento cuidadoso. "
            "A carta lembra que "
            "descansar também faz parte "
            "do progresso."
        ),
        "invertida": (
            "Invertido, o Quatro de Espadas "
            "pode indicar inquietação, "
            "dificuldade em descansar "
            "ou retorno gradual às "
            "atividades após uma pausa. "
            "Também pode representar "
            "esgotamento causado pela "
            "incapacidade de interromper "
            "o ritmo. A carta "
            "aconselha reconhecer os "
            "limites e recuperar "
            "a tranquilidade."
        ),
        "imagem": "quatro_de_espadas.jpg"
    },

    {
        "numero": 5,
        "nome": "Cinco de Espadas",
        "naipe": "Espadas",
        "keywords": ["conflito", "ego", "disputa", "ressentimento"],
        "normal": (
            "O Cinco de Espadas representa "
            "conflitos, disputas e vitórias "
            "que podem ter um custo "
            "emocional elevado. Pode indicar "
            "discussões em que o orgulho "
            "se torna mais importante "
            "que a compreensão. Também "
            "simboliza atitudes egoístas "
            "e dificuldades em aceitar "
            "derrotas. A carta aconselha "
            "avaliar se determinado conflito "
            "realmente merece ser mantido."
        ),
        "invertida": (
            "Invertido, o Cinco de Espadas "
            "pode indicar reconciliação, "
            "abandono de disputas e "
            "reconhecimento de erros. "
            "Também pode representar "
            "ressentimentos persistentes "
            "ou conflitos que continuam "
            "mesmo depois de uma aparente "
            "resolução. A carta aconselha "
            "buscar soluções sem alimentar "
            "novas rivalidades."
        ),
        "imagem": "cinco_de_espadas.jpg"
    },

    {
        "numero": 6,
        "nome": "Seis de Espadas",
        "naipe": "Espadas",
        "keywords": ["transição", "mudança", "superação", "distanciamento"],
        "normal": (
            "O Seis de Espadas representa "
            "transição e afastamento de "
            "situações difíceis. Simboliza "
            "uma jornada em direção "
            "a condições mais tranquilas, "
            "mesmo que o passado "
            "ainda esteja presente "
            "na memória. Pode indicar "
            "mudança, viagem ou "
            "recuperação gradual. "
            "A carta aconselha "
            "seguir adiante com "
            "paciência."
        ),
        "invertida": (
            "Invertido, o Seis de Espadas "
            "pode indicar dificuldade "
            "em abandonar o passado, "
            "mudanças adiadas ou "
            "resistência a uma "
            "transição necessária. "
            "Pode existir sensação "
            "de estar preso "
            "a problemas antigos. "
            "A carta aconselha "
            "identificar o que "
            "impede o avanço "
            "e buscar alternativas."
        ),
        "imagem": "seis_de_espadas.jpg"
    },

    {
        "numero": 7,
        "nome": "Sete de Espadas",
        "naipe": "Espadas",
        "keywords": ["estratégia", "segredo", "cautela", "astúcia"],
        "normal": (
            "O Sete de Espadas representa "
            "estratégia, discrição e "
            "situações que exigem "
            "cautela. Pode indicar "
            "segredos, informações omitidas "
            "ou alguém tentando "
            "alcançar um objetivo "
            "sem revelar completamente "
            "suas intenções. Também "
            "simboliza inteligência e "
            "capacidade de encontrar "
            "soluções alternativas. "
            "A carta recomenda "
            "observar os detalhes."
        ),
        "invertida": (
            "Invertido, o Sete de Espadas "
            "pode representar revelação "
            "de segredos, reconhecimento "
            "de erros ou dificuldade "
            "em sustentar uma estratégia "
            "desonesta. Também pode "
            "indicar culpa e "
            "necessidade de agir "
            "com transparência. "
            "A carta aconselha "
            "abandonar omissões e "
            "assumir responsabilidade "
            "pelas próprias atitudes."
        ),
        "imagem": "sete_de_espadas.jpg"
    },

    {
        "numero": 8,
        "nome": "Oito de Espadas",
        "naipe": "Espadas",
        "keywords": ["limitação", "medo", "insegurança", "bloqueio"],
        "normal": (
            "O Oito de Espadas representa "
            "sensação de limitação, "
            "medo e dificuldade "
            "em enxergar alternativas. "
            "A figura tradicional "
            "está cercada por "
            "espadas, simbolizando "
            "restrições que podem "
            "ser ampliadas pela "
            "própria percepção. "
            "A carta aconselha "
            "questionar pensamentos "
            "limitantes e procurar "
            "novas perspectivas."
        ),
        "invertida": (
            "Invertido, o Oito de Espadas "
            "pode indicar libertação "
            "de limitações mentais, "
            "recuperação da confiança "
            "e reconhecimento de "
            "novas possibilidades. "
            "Também pode representar "
            "medo de assumir "
            "a própria autonomia. "
            "A carta aconselha "
            "dar pequenos passos "
            "em direção à "
            "independência e clareza."
        ),
        "imagem": "oito_de_espadas.jpg"
    },

    {
        "numero": 9,
        "nome": "Nove de Espadas",
        "naipe": "Espadas",
        "keywords": ["ansiedade", "preocupação", "culpa", "insônia"],
        "normal": (
            "O Nove de Espadas representa "
            "preocupações intensas, "
            "pensamentos repetitivos "
            "e sofrimento causado "
            "pela antecipação de "
            "problemas. Pode indicar "
            "culpa, insegurança ou "
            "dificuldade em encontrar "
            "tranquilidade. A carta "
            "convida a separar "
            "medos de fatos "
            "e procurar apoio "
            "para lidar com "
            "preocupações persistentes."
        ),
        "invertida": (
            "Invertido, o Nove de Espadas "
            "pode indicar redução "
            "das preocupações e "
            "recuperação gradual da "
            "tranquilidade. Também pode "
            "representar sentimentos "
            "reprimidos ou dificuldade "
            "em compartilhar aquilo "
            "que está causando "
            "sofrimento. A carta "
            "aconselha procurar "
            "compreensão e evitar "
            "enfrentar tudo sozinho."
        ),
        "imagem": "nove_de_espadas.jpg"
    },

    {
        "numero": 10,
        "nome": "Dez de Espadas",
        "naipe": "Espadas",
        "keywords": ["fim", "esgotamento", "encerramento", "renovação"],
        "normal": (
            "O Dez de Espadas representa "
            "o encerramento de uma "
            "situação difícil e "
            "o reconhecimento de "
            "que determinado ciclo "
            "chegou ao limite. "
            "Pode simbolizar decepção, "
            "esgotamento ou uma "
            "verdade definitiva. "
            "Apesar de sua "
            "imagem intensa, a "
            "carta também aponta "
            "para a possibilidade "
            "de recomeço depois "
            "do encerramento."
        ),
        "invertida": (
            "Invertido, o Dez de Espadas "
            "pode representar recuperação "
            "após uma fase difícil, "
            "resistência a um "
            "encerramento ou dificuldade "
            "em abandonar acontecimentos "
            "passados. Pode indicar "
            "que a situação "
            "está melhorando lentamente. "
            "A carta aconselha "
            "reconhecer o progresso "
            "e permitir que "
            "uma nova etapa comece."
        ),
        "imagem": "dez_de_espadas.jpg"
    },

    {
        "numero": 11,
        "nome": "Valete de Espadas",
        "naipe": "Espadas",
        "keywords": ["curiosidade", "observação", "inteligência", "comunicação"],
        "normal": (
            "O Valete de Espadas representa "
            "curiosidade intelectual, "
            "observação e busca "
            "por conhecimento. Pode "
            "indicar notícias, estudos "
            "ou uma pessoa "
            "atenta aos detalhes. "
            "Simboliza pensamento rápido "
            "e disposição para "
            "questionar informações. "
            "A carta incentiva "
            "aprender, investigar e "
            "comunicar ideias com "
            "clareza."
        ),
        "invertida": (
            "Invertido, o Valete de Espadas "
            "pode indicar fofocas, "
            "comunicação precipitada ou "
            "curiosidade invasiva. "
            "Também pode representar "
            "informações incompletas "
            "e dificuldade em "
            "organizar pensamentos. "
            "A carta aconselha "
            "verificar informações, "
            "evitar julgamentos "
            "precipitados e utilizar "
            "a inteligência com "
            "responsabilidade."
        ),
        "imagem": "valete_de_espadas.jpg"
    },

    {
        "numero": 12,
        "nome": "Cavaleiro de Espadas",
        "naipe": "Espadas",
        "keywords": ["determinação", "velocidade", "ambição", "confronto"],
        "normal": (
            "O Cavaleiro de Espadas representa "
            "determinação intelectual e "
            "ação rápida. Simboliza "
            "alguém que persegue "
            "objetivos com convicção "
            "e não teme "
            "desafios. Pode indicar "
            "decisões importantes, "
            "discussões ou mudanças "
            "repentinas. A carta "
            "incentiva defender ideias "
            "com firmeza, mas "
            "sem abandonar o "
            "bom senso."
        ),
        "invertida": (
            "Invertido, o Cavaleiro de Espadas "
            "pode indicar agressividade "
            "verbal, impulsividade e "
            "falta de consideração "
            "pelas consequências. "
            "Pode existir pressa "
            "excessiva ou tendência "
            "a transformar divergências "
            "em conflitos. A carta "
            "aconselha diminuir a "
            "velocidade, ouvir outras "
            "perspectivas e agir "
            "com responsabilidade."
        ),
        "imagem": "cavaleiro_de_espadas.jpg"
    },

    {
        "numero": 13,
        "nome": "Rainha de Espadas",
        "naipe": "Espadas",
        "keywords": ["independência", "discernimento", "verdade", "objetividade"],
        "normal": (
            "A Rainha de Espadas representa "
            "inteligência, independência e "
            "capacidade de avaliar "
            "situações com objetividade. "
            "Simboliza alguém que "
            "valoriza a verdade "
            "e estabelece limites "
            "claros. Pode indicar "
            "maturidade adquirida através "
            "de experiências e "
            "capacidade de comunicação "
            "direta. A carta "
            "aconselha combinar "
            "racionalidade e sensibilidade."
        ),
        "invertida": (
            "Invertida, a Rainha de Espadas "
            "pode indicar frieza "
            "excessiva, críticas duras "
            "ou dificuldade em "
            "confiar nas pessoas. "
            "Também pode representar "
            "ressentimentos e uso "
            "da inteligência para "
            "ferir outras pessoas. "
            "A carta aconselha "
            "manter a honestidade "
            "sem transformar a "
            "objetividade em insensibilidade."
        ),
        "imagem": "rainha_de_espadas.jpg"
    },

    {
        "numero": 14,
        "nome": "Rei de Espadas",
        "naipe": "Espadas",
        "keywords": ["lógica", "autoridade", "estratégia", "justiça"],
        "normal": (
            "O Rei de Espadas representa "
            "racionalidade, autoridade intelectual "
            "e decisões fundamentadas. "
            "Simboliza alguém que "
            "utiliza conhecimento, experiência "
            "e lógica para "
            "resolver problemas. Pode "
            "indicar liderança estratégica, "
            "justiça e capacidade "
            "de estabelecer regras "
            "claras. A carta "
            "incentiva pensamento crítico "
            "e responsabilidade."
        ),
        "invertida": (
            "Invertido, o Rei de Espadas "
            "pode representar autoritarismo, "
            "manipulação intelectual e "
            "decisões excessivamente frias. "
            "Pode indicar alguém "
            "que utiliza conhecimento "
            "para controlar ou "
            "intimidar. Também pode "
            "representar falta de "
            "discernimento. A carta "
            "aconselha utilizar a "
            "razão com ética "
            "e consideração."
        ),
        "imagem": "rei_de_espadas.jpg"
    },


    # ========================================================
    # OUROS — ELEMENTO TERRA
    # ========================================================

    {
        "numero": 1,
        "nome": "Ás de Ouros",
        "naipe": "Ouros",
        "keywords": ["prosperidade", "oportunidade", "estabilidade", "abundância"],
        "normal": (
            "O Ás de Ouros representa "
            "uma oportunidade concreta "
            "de crescimento material. "
            "Pode indicar início "
            "de trabalho, investimento, "
            "estudo ou projeto "
            "com potencial de "
            "estabilidade. Simboliza prosperidade "
            "construída através de "
            "esforço e planejamento. "
            "A carta aconselha "
            "aproveitar oportunidades reais "
            "e desenvolver bases "
            "sólidas para o futuro."
        ),
        "invertida": (
            "Invertido, o Ás de Ouros "
            "pode indicar oportunidades "
            "perdidas, dificuldades financeiras "
            "ou falta de "
            "planejamento material. "
            "Um projeto pode "
            "estar enfrentando atrasos "
            "ou recursos insuficientes. "
            "A carta aconselha "
            "reavaliar prioridades, organizar "
            "recursos e evitar "
            "decisões financeiras precipitadas."
        ),
        "imagem": "as_de_ouros.jpg"
    },

    {
        "numero": 2,
        "nome": "Dois de Ouros",
        "naipe": "Ouros",
        "keywords": ["adaptação", "equilíbrio", "prioridades", "flexibilidade"],
        "normal": (
            "O Dois de Ouros representa "
            "a necessidade de equilibrar "
            "responsabilidades e administrar "
            "diferentes áreas da vida. "
            "Pode indicar mudanças "
            "financeiras, múltiplos projetos "
            "ou necessidade de "
            "organização. Simboliza flexibilidade "
            "e capacidade de "
            "adaptar-se a circunstâncias "
            "variáveis. A carta "
            "aconselha estabelecer prioridades "
            "e administrar recursos "
            "com inteligência."
        ),
        "invertida": (
            "Invertido, o Dois de Ouros "
            "pode indicar desorganização, "
            "sobrecarga e dificuldade "
            "em equilibrar responsabilidades. "
            "Pode existir instabilidade "
            "financeira ou compromissos "
            "demais para administrar. "
            "A carta aconselha "
            "simplificar tarefas, reorganizar "
            "a rotina e "
            "reconhecer limites."
        ),
        "imagem": "dois_de_ouros.jpg"
    },

    {
        "numero": 3,
        "nome": "Três de Ouros",
        "naipe": "Ouros",
        "keywords": ["colaboração", "trabalho", "habilidade", "reconhecimento"],
        "normal": (
            "O Três de Ouros representa "
            "colaboração, desenvolvimento de "
            "habilidades e reconhecimento "
            "profissional. Pode indicar "
            "trabalho em equipe, "
            "aprendizado com pessoas "
            "experientes ou construção "
            "de um projeto "
            "coletivo. Simboliza dedicação "
            "e valorização da "
            "competência. A carta "
            "aconselha compartilhar conhecimentos "
            "e trabalhar com "
            "objetivos bem definidos."
        ),
        "invertida": (
            "Invertido, o Três de Ouros "
            "pode indicar falta "
            "de cooperação, trabalho "
            "mal organizado ou "
            "dificuldade em reconhecer "
            "as contribuições individuais. "
            "Pode existir falta "
            "de planejamento ou "
            "resistência em aprender. "
            "A carta aconselha "
            "melhorar a comunicação "
            "e estabelecer responsabilidades "
            "mais claras."
        ),
        "imagem": "tres_de_ouros.jpg"
    },

    {
        "numero": 4,
        "nome": "Quatro de Ouros",
        "naipe": "Ouros",
        "keywords": ["segurança", "controle", "apego", "conservação"],
        "normal": (
            "O Quatro de Ouros representa "
            "segurança material, conservação "
            "de recursos e desejo "
            "de estabilidade. Pode "
            "indicar economia, planejamento "
            "financeiro e proteção "
            "do que foi "
            "conquistado. Entretanto, também "
            "pode revelar apego "
            "excessivo ao controle "
            "e medo de "
            "mudanças. A carta "
            "aconselha equilibrar segurança "
            "e generosidade."
        ),
        "invertida": (
            "Invertido, o Quatro de Ouros "
            "pode indicar dificuldade "
            "em administrar recursos, "
            "gastos excessivos ou "
            "libertação de apegos "
            "materiais. Também pode "
            "representar medo de "
            "perder estabilidade. A "
            "carta aconselha compreender "
            "que segurança não "
            "depende apenas de "
            "acumular bens."
        ),
        "imagem": "quatro_de_ouros.jpg"
    },

    {
        "numero": 5,
        "nome": "Cinco de Ouros",
        "naipe": "Ouros",
        "keywords": ["dificuldade", "escassez", "insegurança", "apoio"],
        "normal": (
            "O Cinco de Ouros representa "
            "dificuldades materiais, insegurança "
            "e sensação de "
            "estar desamparado. Pode "
            "indicar preocupações financeiras, "
            "falta de reconhecimento "
            "ou um período "
            "de instabilidade. Entretanto, "
            "a carta também "
            "lembra que apoio "
            "pode estar disponível "
            "mesmo quando é "
            "difícil percebê-lo."
        ),
        "invertida": (
            "Invertido, o Cinco de Ouros "
            "pode representar recuperação "
            "financeira, ajuda recebida "
            "e superação gradual "
            "de dificuldades. Também "
            "pode indicar resistência "
            "em aceitar apoio "
            "ou preocupação excessiva "
            "com a segurança "
            "material. A carta "
            "aconselha reconhecer oportunidades "
            "de reconstrução."
        ),
        "imagem": "cinco_de_ouros.jpg"
    },

    {
        "numero": 6,
        "nome": "Seis de Ouros",
        "naipe": "Ouros",
        "keywords": ["generosidade", "ajuda", "equilíbrio", "partilha"],
        "normal": (
            "O Seis de Ouros representa "
            "generosidade, ajuda e "
            "equilíbrio nas trocas. "
            "Pode indicar apoio "
            "financeiro, reconhecimento profissional "
            "ou alguém oferecendo "
            "ajuda em um "
            "momento importante. Também "
            "fala sobre a "
            "responsabilidade de compartilhar "
            "recursos e conhecimentos. "
            "A carta aconselha "
            "manter relações baseadas "
            "em reciprocidade e "
            "respeito."
        ),
        "invertida": (
            "Invertido, o Seis de Ouros "
            "pode indicar desequilíbrio "
            "nas relações de "
            "ajuda, dependência ou "
            "generosidade acompanhada de "
            "interesses ocultos. Também "
            "pode representar dificuldade "
            "em administrar recursos "
            "compartilhados. A carta "
            "aconselha estabelecer limites "
            "e avaliar se "
            "as trocas são "
            "verdadeiramente justas."
        ),
        "imagem": "seis_de_ouros.jpg"
    },

    {
        "numero": 7,
        "nome": "Sete de Ouros",
        "naipe": "Ouros",
        "keywords": ["paciência", "investimento", "crescimento", "avaliação"],
        "normal": (
            "O Sete de Ouros representa "
            "paciência e avaliação "
            "dos resultados de "
            "um esforço prolongado. "
            "Pode indicar investimentos, "
            "projetos em desenvolvimento "
            "e objetivos que "
            "exigem tempo. A "
            "carta simboliza a "
            "importância de acompanhar "
            "o progresso sem "
            "exigir resultados imediatos. "
            "Seu conselho é "
            "persistir com consciência."
        ),
        "invertida": (
            "Invertido, o Sete de Ouros "
            "pode indicar impaciência, "
            "frustração com resultados "
            "ou investimentos que "
            "não estão produzindo "
            "o esperado. Também "
            "pode representar esforço "
            "aplicado na direção "
            "errada. A carta "
            "aconselha avaliar estratégias "
            "e decidir se "
            "vale a pena "
            "continuar investindo."
        ),
        "imagem": "sete_de_ouros.jpg"
    },

    {
        "numero": 8,
        "nome": "Oito de Ouros",
        "naipe": "Ouros",
        "keywords": ["dedicação", "aprendizado", "disciplina", "aperfeiçoamento"],
        "normal": (
            "O Oito de Ouros representa "
            "dedicação, aperfeiçoamento e "
            "desenvolvimento de habilidades. "
            "Pode indicar estudos, "
            "treinamento ou trabalho "
            "realizado com atenção "
            "aos detalhes. Simboliza "
            "a construção gradual "
            "da competência através "
            "da prática. A "
            "carta aconselha valorizar "
            "o aprendizado contínuo "
            "e manter disciplina."
        ),
        "invertida": (
            "Invertido, o Oito de Ouros "
            "pode indicar falta "
            "de dedicação, desinteresse "
            "ou dificuldade em "
            "manter a qualidade "
            "do trabalho. Também "
            "pode representar perfeccionismo "
            "excessivo e esforço "
            "sem direção. A "
            "carta aconselha recuperar "
            "a concentração e "
            "encontrar equilíbrio entre "
            "qualidade e produtividade."
        ),
        "imagem": "oito_de_ouros.jpg"
    },

    {
        "numero": 9,
        "nome": "Nove de Ouros",
        "naipe": "Ouros",
        "keywords": ["independência", "prosperidade", "conforto", "autonomia"],
        "normal": (
            "O Nove de Ouros representa "
            "independência, conforto e "
            "resultados conquistados através "
            "de esforço pessoal. "
            "Pode indicar estabilidade "
            "financeira, autonomia e "
            "satisfação com as "
            "próprias realizações. Também "
            "simboliza refinamento, tranquilidade "
            "e capacidade de "
            "aproveitar os frutos "
            "do trabalho. A "
            "carta incentiva reconhecer "
            "o próprio valor."
        ),
        "invertida": (
            "Invertido, o Nove de Ouros "
            "pode indicar dependência "
            "financeira, insegurança ou "
            "aparência de prosperidade "
            "sem estabilidade real. "
            "Também pode representar "
            "gastos excessivos e "
            "dificuldade em reconhecer "
            "conquistas pessoais. A "
            "carta aconselha fortalecer "
            "a autonomia e "
            "reavaliar prioridades materiais."
        ),
        "imagem": "nove_de_ouros.jpg"
    },

    {
        "numero": 10,
        "nome": "Dez de Ouros",
        "naipe": "Ouros",
        "keywords": ["legado", "família", "estabilidade", "patrimônio"],
        "normal": (
            "O Dez de Ouros representa "
            "estabilidade duradoura, segurança "
            "familiar e construção "
            "de um legado. "
            "Pode indicar prosperidade, "
            "patrimônio, reconhecimento e "
            "conquistas compartilhadas entre "
            "gerações. Também simboliza "
            "raízes, tradição e "
            "proteção material. A "
            "carta aconselha pensar "
            "no futuro e "
            "construir bases que "
            "possam beneficiar outras pessoas."
        ),
        "invertida": (
            "Invertido, o Dez de Ouros "
            "pode indicar conflitos "
            "familiares, instabilidade patrimonial "
            "ou divergências sobre "
            "valores e tradições. "
            "Também pode representar "
            "preocupações financeiras e "
            "falta de planejamento "
            "a longo prazo. "
            "A carta aconselha "
            "resolver questões materiais "
            "com diálogo e "
            "responsabilidade."
        ),
        "imagem": "dez_de_ouros.jpg"
    },

    {
        "numero": 11,
        "nome": "Valete de Ouros",
        "naipe": "Ouros",
        "keywords": ["estudo", "oportunidade", "praticidade", "desenvolvimento"],
        "normal": (
            "O Valete de Ouros representa "
            "disposição para aprender, "
            "planejamento e interesse "
            "em oportunidades concretas. "
            "Pode indicar estudos, "
            "novos projetos ou "
            "uma proposta profissional. "
            "Simboliza responsabilidade e "
            "curiosidade voltada para "
            "resultados práticos. A "
            "carta incentiva desenvolver "
            "habilidades e transformar "
            "ideias em objetivos "
            "realistas."
        ),
        "invertida": (
            "Invertido, o Valete de Ouros "
            "pode indicar procrastinação, "
            "falta de planejamento "
            "ou dificuldade em "
            "manter o compromisso "
            "com os estudos "
            "e projetos. Também "
            "pode representar oportunidades "
            "desperdiçadas por falta "
            "de preparação. A "
            "carta aconselha estabelecer "
            "metas e desenvolver "
            "hábitos consistentes."
        ),
        "imagem": "valete_de_ouros.jpg"
    },

    {
        "numero": 12,
        "nome": "Cavaleiro de Ouros",
        "naipe": "Ouros",
        "keywords": ["responsabilidade", "constância", "paciência", "dedicação"],
        "normal": (
            "O Cavaleiro de Ouros representa "
            "responsabilidade, constância e "
            "trabalho realizado com "
            "paciência. Simboliza alguém "
            "que prefere resultados "
            "duradouros a conquistas "
            "imediatas. Pode indicar "
            "compromisso profissional, organização "
            "e fidelidade às "
            "próprias responsabilidades. A "
            "carta aconselha avançar "
            "com disciplina e "
            "confiar no progresso "
            "gradual."
        ),
        "invertida": (
            "Invertido, o Cavaleiro de Ouros "
            "pode indicar estagnação, "
            "teimosia e excesso "
            "de rotina. Também "
            "pode representar preguiça, "
            "desorganização ou resistência "
            "a mudanças necessárias. "
            "A carta aconselha "
            "reavaliar métodos e "
            "encontrar maneiras mais "
            "eficientes de alcançar "
            "objetivos."
        ),
        "imagem": "cavaleiro_de_ouros.jpg"
    },

    {
        "numero": 13,
        "nome": "Rainha de Ouros",
        "naipe": "Ouros",
        "keywords": ["acolhimento", "prosperidade", "praticidade", "segurança"],
        "normal": (
            "A Rainha de Ouros representa "
            "praticidade, generosidade e "
            "capacidade de construir "
            "um ambiente seguro. "
            "Simboliza alguém que "
            "equilibra responsabilidades materiais "
            "e cuidado emocional. "
            "Pode indicar estabilidade "
            "financeira, administração eficiente "
            "e acolhimento familiar. "
            "A carta aconselha "
            "valorizar o conforto, "
            "a segurança e "
            "o cuidado cotidiano."
        ),
        "invertida": (
            "Invertida, a Rainha de Ouros "
            "pode indicar desequilíbrio "
            "entre trabalho e "
            "vida pessoal, preocupação "
            "excessiva com dinheiro "
            "ou negligência das "
            "próprias necessidades. Também "
            "pode representar dependência "
            "material e insegurança. "
            "A carta aconselha "
            "reorganizar prioridades e "
            "recuperar a estabilidade."
        ),
        "imagem": "rainha_de_ouros.jpg"
    },

    {
        "numero": 14,
        "nome": "Rei de Ouros",
        "naipe": "Ouros",
        "keywords": ["riqueza", "estabilidade", "sucesso", "experiência"],
        "normal": (
            "O Rei de Ouros representa "
            "prosperidade, experiência e "
            "capacidade de administrar "
            "recursos com sabedoria. "
            "Simboliza estabilidade material, "
            "liderança responsável e "
            "resultados construídos ao "
            "longo do tempo. "
            "Pode indicar sucesso "
            "profissional, segurança financeira "
            "e maturidade prática. "
            "A carta aconselha "
            "utilizar recursos com "
            "responsabilidade e visão "
            "de longo prazo."
        ),
        "invertida": (
            "Invertido, o Rei de Ouros "
            "pode indicar ganância, "
            "materialismo excessivo ou "
            "uso irresponsável de "
            "recursos. Também pode "
            "representar insegurança financeira, "
            "rigidez e dificuldade "
            "em compartilhar conquistas. "
            "A carta aconselha "
            "reavaliar a relação "
            "com dinheiro, poder "
            "e estabilidade."
        ),
        "imagem": "rei_de_ouros.jpg"
    }

]


# ============================================================
# FUNÇÕES DE CONSULTA
# ============================================================

def normalizar_nome(nome):
    """
    Normaliza nomes para permitir buscas sem diferença
    entre letras maiúsculas, minúsculas e acentos.
    """
    nome = str(nome).strip().lower()

    nome = unicodedata.normalize("NFD", nome)

    nome = "".join(
        caractere
        for caractere in nome
        if unicodedata.category(caractere) != "Mn"
    )

    return nome


def retornar_todas_as_cartas():
    """
    Retorna a lista completa das 78 cartas.
    """
    return CARTAS.copy()


def buscar_carta(nome):
    """
    Busca uma carta pelo nome.

    Exemplo:
        buscar_carta("A Lua")
        buscar_carta("o mago")
        buscar_carta("As de Copas")

    A busca ignora maiúsculas, minúsculas e acentos.
    Retorna None caso não encontre a carta.
    """

    nome_procurado = normalizar_nome(nome)

    for carta in CARTAS:

        if normalizar_nome(carta["nome"]) == nome_procurado:
            return carta

    return None


def sortear_cartas(quantidade=1, com_orientacao=True):
    """
    Sorteia cartas aleatórias sem repetição.

    Parâmetros:
        quantidade:
            Quantidade de cartas que serão sorteadas.

        com_orientacao:
            Se True, cada carta recebe aleatoriamente
            orientação normal ou invertida.

    Cada carta sorteada recebe:
        orientacao
        significado

    Exemplo:
        cartas = sortear_cartas(3)

    """

    if not isinstance(quantidade, int):
        raise TypeError("A quantidade precisa ser um número inteiro.")

    if quantidade < 1:
        raise ValueError("A quantidade precisa ser pelo menos 1.")

    if quantidade > len(CARTAS):
        raise ValueError(
            f"Não é possível sortear mais de {len(CARTAS)} cartas."
        )

    sorteadas = random.sample(CARTAS, quantidade)

    resultado = []

    for carta in sorteadas:

        carta_sorteada = carta.copy()

        if com_orientacao:

            orientacao = random.choice(["normal", "invertida"])

            carta_sorteada["orientacao"] = orientacao

            carta_sorteada["significado"] = carta_sorteada[orientacao]

        else:

            carta_sorteada["orientacao"] = "normal"

            carta_sorteada["significado"] = carta_sorteada["normal"]

        resultado.append(carta_sorteada)

    return resultado


def sortear_carta():
    """
    Sorteia uma única carta com orientação aleatória.

    Retorna um dicionário contendo todos os dados
    da carta e seu significado correspondente.
    """

    return sortear_cartas(1)[0]


def contar_cartas():
    """
    Retorna a quantidade de cartas cadastradas.
    """

    return len(CARTAS)


def listar_cartas_por_naipe(naipe):
    """
    Retorna todas as cartas de um determinado naipe.

    Exemplos:
        listar_cartas_por_naipe("Paus")
        listar_cartas_por_naipe("Copas")
        listar_cartas_por_naipe("Espadas")
        listar_cartas_por_naipe("Ouros")
        listar_cartas_por_naipe("Arcano Maior")
    """

    naipe_procurado = normalizar_nome(naipe)

    return [
        carta
        for carta in CARTAS
        if normalizar_nome(carta["naipe"]) == naipe_procurado
    ]


# ============================================================
# VERIFICAÇÃO DA BASE DE DADOS
# ============================================================

def verificar_banco():
    """
    Confere se existem exatamente 78 cartas,
    com a distribuição correta entre os arcanos.
    """

    maiores = listar_cartas_por_naipe("Arcano Maior")
    paus = listar_cartas_por_naipe("Paus")
    copas = listar_cartas_por_naipe("Copas")
    espadas = listar_cartas_por_naipe("Espadas")
    ouros = listar_cartas_por_naipe("Ouros")

    assert len(CARTAS) == 78, "O banco precisa ter 78 cartas."

    assert len(maiores) == 22, "Devem existir 22 Arcanos Maiores."

    assert len(paus) == 14, "Devem existir 14 cartas de Paus."

    assert len(copas) == 14, "Devem existir 14 cartas de Copas."

    assert len(espadas) == 14, "Devem existir 14 cartas de Espadas."

    assert len(ouros) == 14, "Devem existir 14 cartas de Ouros."

    nomes = [normalizar_nome(carta["nome"]) for carta in CARTAS]

    assert len(nomes) == len(set(nomes)), "Existem cartas duplicadas."

    for carta in CARTAS:

        campos_obrigatorios = [
            "numero",
            "nome",
            "naipe",
            "keywords",
            "normal",
            "invertida",
            "imagem"
        ]

        for campo in campos_obrigatorios:

            assert campo in carta, (
                f"Campo ausente na carta {carta['nome']}: {campo}"
            )

            valor = carta[campo]
            # O numero 0 é válido para O Louco; não deve ser tratado como vazio.
            if campo == "numero":
                assert valor is not None and valor != "", (
                    f"Campo vazio na carta {carta['nome']}: {campo}"
                )
            else:
                assert valor, (
                    f"Campo vazio na carta {carta['nome']}: {campo}"
                )

    return True


# ============================================================
# EXECUÇÃO DA VERIFICAÇÃO
# ============================================================

if __name__ == "__main__":

    verificar_banco()

    print("╔══════════════════════════════════╗")
    print("║         ARCANA TAROT             ║")
    print("║      Banco de cartas ativo       ║")
    print("╚══════════════════════════════════╝")

    print()

    print(f"Total de cartas: {contar_cartas()}")

    print(f"Arcanos Maiores: {len(listar_cartas_por_naipe('Arcano Maior'))}")

    print(f"Cartas de Paus: {len(listar_cartas_por_naipe('Paus'))}")

    print(f"Cartas de Copas: {len(listar_cartas_por_naipe('Copas'))}")

    print(f"Cartas de Espadas: {len(listar_cartas_por_naipe('Espadas'))}")

    print(f"Cartas de Ouros: {len(listar_cartas_por_naipe('Ouros'))}")

    print()

    print("Verificação concluída: 78 cartas cadastradas.")

    print()
    print("Exemplo de sorteio:")

    carta = sortear_carta()

    print(f"Nome: {carta['nome']}")
    print(f"Naipe: {carta['naipe']}")
    print(f"Orientação: {carta['orientacao']}")
    print(f"Significado: {carta['significado']}")

