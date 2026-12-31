
// =====================================================
// DATASELF AI — MULTILINGUAL FRONTEND
// Russian / English / Azerbaijani
// =====================================================

const area = document.getElementById('messages');
const input = document.getElementById('input');
const language = document.getElementById('language');

const LANGUAGE_KEY = 'dataself_language';

let latestAnalysis = null;
let latestFinancialAudit = null;
let currentChatId = 'default';
let selectedDiagnosticId = localStorage.getItem('dataself_selected_diagnostic') || null;
let chats = [];
let diagnosticsHistoryItems = null;
let activePage = localStorage.getItem('dataself_active_page') || 'dashboard';

// =====================================================
// TRANSLATIONS
// =====================================================

const translations = {
    ru: {
        documentTitle: 'DataSelf AI — Платформа анализа данных',
        workspace: 'РАБОЧАЯ ОБЛАСТЬ',
        dataQuality: 'Качество данных',
        dashboard: 'Панель управления',
        dataAnalysis: 'Анализ данных',
        diagnostics: 'Диагностика',
        aiAnalyst: 'AI Аналитик',
        reports: 'Отчёты',
        financialAudit: 'Финансовый аудит',
        financialAuditTitle: 'AI Financial Auditor',
        financialAuditDescription: 'Независимая проверка финансовых данных ERP.',
        auditUploadTitle: 'Загрузите финансовые данные',
        auditUploadDescription: 'Загрузите выгрузку счетов или операций в CSV или XLSX.',
        runAudit: 'Запустить финансовый аудит', auditRecords: 'Проверено записей', auditFindings: 'Найдено замечаний', auditFindingsTitle: 'Результаты аудита', auditDisclaimer: 'Результаты требуют проверки человеком и не являются доказательством мошенничества или автоматическим исправлением.', auditCorrectionTitle: 'Предлагаемые исправления', auditCorrectionIntro: 'Выберите предложения и подтвердите. Исходный файл не изменяется.', auditOldValue: 'Было', auditNewValue: 'Станет', auditApprove: 'Подтвердить выбранные исправления и скачать копию', auditNoCorrections: 'Безопасных форматных исправлений не найдено.', auditConfirm: 'Подтвердить выбранные исправления?', auditApplied: 'Исправленная копия подготовлена.', auditNoSelection: 'Сначала выберите исправления.', auditCorrectionError: 'Не удалось подготовить исправленную копию.', auditNoFindings: 'По поддерживаемым правилам проблем не обнаружено.', auditRunning: 'Выполняется финансовый аудит...', auditDone: 'Финансовый аудит завершён.', auditError: 'Ошибка финансового аудита', auditRows: 'Строки', auditCritical: 'Критично', auditWarning: 'Предупреждение', auditInfo: 'Информация', auditRecommendation: 'Рекомендация: сверить исходные документы и историю операций.', auditAiExplanation: 'Объяснение AI', auditHistoryTitle: 'Последние аудиты', auditHistoryEmpty: 'История аудитов пока пуста.', ruleDuplicateInvoice: 'Повторяющийся номер счёта', ruleDuplicateTx: 'Повторяющийся идентификатор операции', ruleZero: 'Нулевая сумма операции', ruleNegative: 'Отрицательная сумма операции', ruleOverdue: 'Возможная просроченная задолженность', ruleBadAmount: 'Некорректный формат суммы', ruleMissingAmount: 'Не найдена колонка суммы',
        myChats: 'МОИ ЧАТЫ',
        newChat: 'Создать новый чат',
        newChatName: 'Новый диалог',
        mainChat: 'Основной диалог',
        testChat: 'Тестовый чат',
        loadingChats: 'Загрузка чатов...',
        noChats: 'Чатов пока нет',
        chatsError: 'Ошибка загрузки чатов',
        messagesError: 'Не удалось загрузить сообщения',
        historyError: 'Не удалось загрузить историю',
        createChatError: 'Не удалось создать чат',
        loadingMessages: 'Загрузка сообщений...',
        systemOnline: 'Система онлайн',
        checking: 'Проверка…',
        dataIntelligence: 'СИСТЕМА АНАЛИЗА ДАННЫХ',
        welcomeTitle: 'Добро пожаловать в DataSelf AI',
        welcomeDescription: 'Интеллектуальная диагностика корпоративных данных.',
        rowsChecked: 'Проверено строк',
        totalProcessed: 'Всего обработано',
        problemsFound: 'Найдено проблем',
        detectedAnomalies: 'Обнаруженные аномалии',
        criticalErrors: 'Критические ошибки',
        requireReview: 'Требуют проверки',
        warnings: 'Предупреждения',
        quickActions: 'Быстрые действия',
        startAnalysis: 'Начни анализ корпоративных данных',
        analyzeData: 'Анализ данных',
        uploadCsvExcel: 'Загрузить CSV или Excel',
        analysisRecommendations: 'Анализ и рекомендации',
        erpErrorCheck: 'Проверка ошибок ERP',
        latestAnalysis: 'Последний анализ',
        latestResults: 'Результаты последней проверки',
        noAnalyses: 'Анализы ещё не проводились.',
        uploadData: 'Загрузка данных',
        supportedFiles: 'Поддерживаются файлы CSV и XLSX до 20 МБ.',
        uploadBusinessFile: 'Загрузи корпоративный файл',
        selectExcelCsv: 'Выбери Excel или CSV для автоматической диагностики.',
        chooseFile: 'Выбрать файл',
        noFileSelected: 'Файл не выбран',
        runAnalysis: 'Запустить анализ',
        diagnosticResults: 'Результаты диагностики',
        diagnosticsCenter: 'Центр диагностики',
        detectedProblems: 'Обнаруженные проблемы и аномалии.',
        uploadToSeeDiagnostics: 'Загрузи файл, чтобы увидеть диагностику.',
        diagnosticsHistory: 'История диагностик',
        previousChecks: 'Ранее проведённые проверки файлов.',
        loadingDiagnosticsHistory: 'Загрузка истории диагностик...',
        aiExplanation: 'Интеллектуальное объяснение результатов диагностики.',
        selectedDiagnostic: 'Выбранная диагностика:',
        latestDiagnostic: 'Последняя диагностика',
        reportAfterAnalysis: 'AI-отчёт появится после анализа файла.',
        assistantTitle: 'Ассистент DataSelf AI',
        askAboutErp: 'Задай вопрос об ERP, данных или диагностике.',
        chatWelcome: 'Привет. Я DataSelf AI.',
        howCanHelp: 'Чем могу помочь?',
        sampleOracle: 'Объясни архитектуру Oracle ERP',
        messagePlaceholder: 'Напиши сообщение...',
        latestReport: 'Последний сформированный отчёт.',
        noReports: 'Отчётов пока нет.',
        fileNotSelected: 'Файл не выбран',
        supportedOnly: 'Поддерживаются только CSV и XLSX.',
        fileTooLarge: 'Размер файла не должен превышать 20 МБ.',
        analyzingFile: 'Выполняется анализ файла...',
        analysisComplete: 'Анализ успешно завершён.',
        analysisError: 'Ошибка анализа файла',
        analysisNotDone: 'Анализ не выполнен',
        noAnalysisData: 'Нет данных анализа.',
        noProblems: 'Проблем не обнаружено.',
        detectedProblem: 'Обнаружена проблема',
        unspecified: 'Не указан',
        aiReportMissing: 'AI-отчёт не получен.',
        unknown: 'Неизвестен',
        file: 'Файл',
        rows: 'Строк',
        problems: 'Проблем',
        reportTitle: 'Отчёт по анализу файла',
        totalProblems: 'Всего проблем',
        critical: 'Критические',
        warning: 'Предупреждения',
        notSelected: 'Не выбрана',
        loadingHistoryError: 'Ошибка загрузки истории диагностик',
        emptyHistory: 'История диагностик пока пуста.',
        openDiagnosticError: 'Не удалось открыть диагностику',
        user: 'ВЫ',
        cloudConnected: 'Облачная модель подключена',
        demoMode: 'Демо-режим · API не настроен',
        serverOffline: 'Нет связи с сервером',
        serverUnavailable: 'Сервер недоступен',
        serverError: 'Ошибка сервера',
        noReply: 'Нет ответа от AI.'
    },

    en: {
        documentTitle: 'DataSelf AI — Intelligence Platform',
        workspace: 'WORKSPACE',
        dataQuality: 'Data Quality',
        dashboard: 'Dashboard',
        dataAnalysis: 'Data Analysis',
        diagnostics: 'Diagnostics',
        aiAnalyst: 'AI Analyst',
        reports: 'Reports',
        financialAudit: 'Financial Audit', financialAuditTitle: 'AI Financial Auditor', financialAuditDescription: 'Independent checks of ERP financial data.', auditUploadTitle: 'Upload financial data', auditUploadDescription: 'Upload an invoice or transaction export in CSV or XLSX format.', runAudit: 'Run Financial Audit', auditRecords: 'Records checked', auditFindings: 'Findings', auditFindingsTitle: 'Audit findings', auditDisclaimer: 'Findings require human review; they are not proof of fraud or automatic corrections.', auditCorrectionTitle: 'Suggested corrections', auditCorrectionIntro: 'Select suggestions and confirm. The original file will not be changed.', auditOldValue: 'Before', auditNewValue: 'After', auditApprove: 'Approve selected corrections and download a copy', auditNoCorrections: 'No safe formatting corrections found.', auditConfirm: 'Approve the selected corrections?', auditApplied: 'Corrected copy is ready.', auditNoSelection: 'Select corrections first.', auditCorrectionError: 'Could not prepare the corrected copy.', auditNoFindings: 'No issues found by the supported rules.', auditRunning: 'Running financial audit...', auditDone: 'Financial audit completed.', auditError: 'Financial audit error', auditRows: 'Rows', auditCritical: 'Critical', auditWarning: 'Warning', auditInfo: 'Information', auditRecommendation: 'Recommendation: verify source documents and transaction history.', auditAiExplanation: 'AI explanation', auditHistoryTitle: 'Recent audit history', auditHistoryEmpty: 'No audit history yet.', ruleDuplicateInvoice: 'Duplicate invoice number', ruleDuplicateTx: 'Duplicate transaction identifier', ruleZero: 'Zero-value transaction', ruleNegative: 'Negative transaction amount', ruleOverdue: 'Potential overdue receivable/payable', ruleBadAmount: 'Invalid amount format', ruleMissingAmount: 'Amount column not found',
        myChats: 'MY CHATS',
        newChat: 'Create new chat',
        newChatName: 'New chat',
        mainChat: 'Main chat',
        testChat: 'Test chat',
        loadingChats: 'Loading chats...',
        noChats: 'No chats yet',
        chatsError: 'Failed to load chats',
        messagesError: 'Failed to load messages',
        historyError: 'Failed to load history',
        createChatError: 'Failed to create chat',
        loadingMessages: 'Loading messages...',
        systemOnline: 'System online',
        checking: 'Checking…',
        dataIntelligence: 'DATA INTELLIGENCE SYSTEM',
        welcomeTitle: 'Welcome to DataSelf AI',
        welcomeDescription: 'Intelligent enterprise data diagnostics.',
        rowsChecked: 'Rows checked',
        totalProcessed: 'Total processed',
        problemsFound: 'Problems found',
        detectedAnomalies: 'Detected anomalies',
        criticalErrors: 'Critical errors',
        requireReview: 'Require review',
        warnings: 'Warnings',
        quickActions: 'Quick Actions',
        startAnalysis: 'Start analyzing enterprise data',
        analyzeData: 'Data Analysis',
        uploadCsvExcel: 'Upload CSV or Excel',
        analysisRecommendations: 'Analysis and recommendations',
        erpErrorCheck: 'ERP error checking',
        latestAnalysis: 'Latest Analysis',
        latestResults: 'Results of the latest check',
        noAnalyses: 'No analyses have been performed yet.',
        uploadData: 'Upload Data',
        supportedFiles: 'CSV and XLSX files up to 20 MB are supported.',
        uploadBusinessFile: 'Upload an enterprise file',
        selectExcelCsv: 'Select Excel or CSV for automatic diagnostics.',
        chooseFile: 'Choose File',
        noFileSelected: 'No file selected',
        runAnalysis: 'Run Analysis',
        diagnosticResults: 'Diagnostic Results',
        diagnosticsCenter: 'Diagnostics Center',
        detectedProblems: 'Detected problems and anomalies.',
        uploadToSeeDiagnostics: 'Upload a file to view diagnostics.',
        diagnosticsHistory: 'Diagnostics History',
        previousChecks: 'Previously performed file checks.',
        loadingDiagnosticsHistory: 'Loading diagnostics history...',
        aiExplanation: 'Intelligent explanation of diagnostic results.',
        selectedDiagnostic: 'Selected diagnostic:',
        latestDiagnostic: 'Latest diagnostic',
        reportAfterAnalysis: 'The AI report will appear after file analysis.',
        assistantTitle: 'DataSelf AI Assistant',
        askAboutErp: 'Ask a question about ERP, data, or diagnostics.',
        chatWelcome: 'Hello. I am DataSelf AI.',
        howCanHelp: 'How can I help?',
        sampleOracle: 'Explain Oracle ERP architecture',
        messagePlaceholder: 'Write a message...',
        latestReport: 'Most recently generated report.',
        noReports: 'No reports yet.',
        fileNotSelected: 'No file selected',
        supportedOnly: 'Only CSV and XLSX files are supported.',
        fileTooLarge: 'File size must not exceed 20 MB.',
        analyzingFile: 'Analyzing file...',
        analysisComplete: 'Analysis completed successfully.',
        analysisError: 'File analysis error',
        analysisNotDone: 'Analysis was not completed',
        noAnalysisData: 'No analysis data.',
        noProblems: 'No problems detected.',
        detectedProblem: 'Problem detected',
        unspecified: 'Not specified',
        aiReportMissing: 'AI report was not received.',
        unknown: 'Unknown',
        file: 'File',
        rows: 'Rows',
        problems: 'Problems',
        reportTitle: 'File Analysis Report',
        totalProblems: 'Total problems',
        critical: 'Critical',
        warning: 'Warnings',
        notSelected: 'Not selected',
        loadingHistoryError: 'Failed to load diagnostics history',
        emptyHistory: 'Diagnostics history is empty.',
        openDiagnosticError: 'Failed to open diagnostic',
        user: 'YOU',
        cloudConnected: 'Cloud model connected',
        demoMode: 'Demo mode · API not configured',
        serverOffline: 'No connection to server',
        serverUnavailable: 'Server unavailable',
        serverError: 'Server error',
        noReply: 'No response from AI.'
    },

    az: {
        documentTitle: 'DataSelf AI — Məlumatların təhlili platforması',
        workspace: 'İŞ SAHƏSİ',
        dataQuality: 'Məlumat keyfiyyəti',
        dashboard: 'İdarə paneli',
        dataAnalysis: 'Məlumatların təhlili',
        diagnostics: 'Diaqnostika',
        aiAnalyst: 'AI Analitik',
        reports: 'Hesabatlar',
        financialAudit: 'Maliyyə auditi', financialAuditTitle: 'AI Financial Auditor', financialAuditDescription: 'ERP maliyyə məlumatlarının müstəqil yoxlanılması.', auditUploadTitle: 'Maliyyə məlumatlarını yükləyin', auditUploadDescription: 'Hesab-faktura və ya əməliyyat faylını CSV və ya XLSX formatında yükləyin.', runAudit: 'Maliyyə auditinə başla', auditRecords: 'Yoxlanılmış qeydlər', auditFindings: 'Aşkarlanmış qeydlər', auditFindingsTitle: 'Audit nəticələri', auditDisclaimer: 'Nəticələr insan tərəfindən yoxlanılmalıdır; bunlar fırıldaqçılığın sübutu və ya avtomatik düzəliş deyil.', auditCorrectionTitle: 'Təklif olunan düzəlişlər', auditCorrectionIntro: 'Təklifləri seçin və təsdiqləyin. İlkin fayl dəyişdirilmir.', auditOldValue: 'Əvvəl', auditNewValue: 'Sonra', auditApprove: 'Seçilmiş düzəlişləri təsdiqləyin və surəti yükləyin', auditNoCorrections: 'Təhlükəsiz format düzəlişi tapılmadı.', auditConfirm: 'Seçilmiş düzəlişləri təsdiqləyirsiniz?', auditApplied: 'Düzəldilmiş surət hazırdır.', auditNoSelection: 'Əvvəlcə düzəlişləri seçin.', auditCorrectionError: 'Düzəldilmiş surəti hazırlamaq mümkün olmadı.', auditNoFindings: 'Dəstəklənən qaydalar üzrə problem aşkarlanmadı.', auditRunning: 'Maliyyə auditi aparılır...', auditDone: 'Maliyyə auditi tamamlandı.', auditError: 'Maliyyə auditi xətası', auditRows: 'Sətirlər', auditCritical: 'Kritik', auditWarning: 'Xəbərdarlıq', auditInfo: 'Məlumat', auditRecommendation: 'Tövsiyə: ilkin sənədləri və əməliyyat tarixçəsini yoxlayın.', auditAiExplanation: 'AI izahı', auditHistoryTitle: 'Son auditlər', auditHistoryEmpty: 'Audit tarixçəsi hələ boşdur.', ruleDuplicateInvoice: 'Təkrarlanan hesab-faktura nömrəsi', ruleDuplicateTx: 'Təkrarlanan əməliyyat identifikatoru', ruleZero: 'Sıfır məbləğli əməliyyat', ruleNegative: 'Mənfi əməliyyat məbləği', ruleOverdue: 'Mümkün gecikmiş debitor/kreditor borcu', ruleBadAmount: 'Məbləğin formatı yanlışdır', ruleMissingAmount: 'Məbləğ sütunu tapılmadı',
        myChats: 'MƏNİM SÖHBƏTLƏRİM',
        newChat: 'Yeni söhbət yarat',
        newChatName: 'Yeni söhbət',
        mainChat: 'Əsas söhbət',
        testChat: 'Test söhbəti',
        loadingChats: 'Söhbətlər yüklənir...',
        noChats: 'Hələ söhbət yoxdur',
        chatsError: 'Söhbətləri yükləmək mümkün olmadı',
        messagesError: 'Mesajları yükləmək mümkün olmadı',
        historyError: 'Tarixçəni yükləmək mümkün olmadı',
        createChatError: 'Söhbət yaratmaq mümkün olmadı',
        loadingMessages: 'Mesajlar yüklənir...',
        systemOnline: 'Sistem onlayndır',
        checking: 'Yoxlanılır…',
        dataIntelligence: 'MƏLUMAT ANALİTİKASI SİSTEMİ',
        welcomeTitle: 'DataSelf AI-yə xoş gəlmisiniz',
        welcomeDescription: 'Korporativ məlumatların intellektual diaqnostikası.',
        rowsChecked: 'Yoxlanılmış sətirlər',
        totalProcessed: 'Ümumi emal edilib',
        problemsFound: 'Aşkar edilmiş problemlər',
        detectedAnomalies: 'Aşkar edilmiş anomaliyalar',
        criticalErrors: 'Kritik xətalar',
        requireReview: 'Yoxlama tələb edir',
        warnings: 'Xəbərdarlıqlar',
        quickActions: 'Sürətli əməliyyatlar',
        startAnalysis: 'Korporativ məlumatların təhlilinə başla',
        analyzeData: 'Məlumatların təhlili',
        uploadCsvExcel: 'CSV və ya Excel yüklə',
        analysisRecommendations: 'Təhlil və tövsiyələr',
        erpErrorCheck: 'ERP xətalarının yoxlanılması',
        latestAnalysis: 'Son təhlil',
        latestResults: 'Son yoxlamanın nəticələri',
        noAnalyses: 'Hələ təhlil aparılmayıb.',
        uploadData: 'Məlumatların yüklənməsi',
        supportedFiles: '20 MB-a qədər CSV və XLSX faylları dəstəklənir.',
        uploadBusinessFile: 'Korporativ faylı yüklə',
        selectExcelCsv: 'Avtomatik diaqnostika üçün Excel və ya CSV seçin.',
        chooseFile: 'Fayl seç',
        noFileSelected: 'Fayl seçilməyib',
        runAnalysis: 'Təhlilə başla',
        diagnosticResults: 'Diaqnostika nəticələri',
        diagnosticsCenter: 'Diaqnostika mərkəzi',
        detectedProblems: 'Aşkar edilmiş problemlər və anomaliyalar.',
        uploadToSeeDiagnostics: 'Diaqnostikanı görmək üçün fayl yükləyin.',
        diagnosticsHistory: 'Diaqnostika tarixçəsi',
        previousChecks: 'Əvvəllər aparılmış fayl yoxlamaları.',
        loadingDiagnosticsHistory: 'Diaqnostika tarixçəsi yüklənir...',
        aiExplanation: 'Diaqnostika nəticələrinin intellektual izahı.',
        selectedDiagnostic: 'Seçilmiş diaqnostika:',
        latestDiagnostic: 'Son diaqnostika',
        reportAfterAnalysis: 'AI hesabatı fayl təhlilindən sonra görünəcək.',
        assistantTitle: 'DataSelf AI köməkçisi',
        askAboutErp: 'ERP, məlumatlar və ya diaqnostika haqqında sual verin.',
        chatWelcome: 'Salam. Mən DataSelf AI-yəm.',
        howCanHelp: 'Sizə necə kömək edə bilərəm?',
        sampleOracle: 'Oracle ERP arxitekturasını izah et',
        messagePlaceholder: 'Mesajınızı yazın...',
        latestReport: 'Son yaradılmış hesabat.',
        noReports: 'Hələ hesabat yoxdur.',
        fileNotSelected: 'Fayl seçilməyib',
        supportedOnly: 'Yalnız CSV və XLSX faylları dəstəklənir.',
        fileTooLarge: 'Faylın ölçüsü 20 MB-dan çox olmamalıdır.',
        analyzingFile: 'Fayl təhlil edilir...',
        analysisComplete: 'Təhlil uğurla tamamlandı.',
        analysisError: 'Fayl təhlili xətası',
        analysisNotDone: 'Təhlil tamamlanmadı',
        noAnalysisData: 'Təhlil məlumatı yoxdur.',
        noProblems: 'Problem aşkar edilmədi.',
        detectedProblem: 'Problem aşkar edildi',
        unspecified: 'Göstərilməyib',
        aiReportMissing: 'AI hesabatı alınmadı.',
        unknown: 'Naməlum',
        file: 'Fayl',
        rows: 'Sətirlər',
        problems: 'Problemlər',
        reportTitle: 'Fayl təhlili hesabatı',
        totalProblems: 'Ümumi problemlər',
        critical: 'Kritik',
        warning: 'Xəbərdarlıqlar',
        notSelected: 'Seçilməyib',
        loadingHistoryError: 'Diaqnostika tarixçəsini yükləmək mümkün olmadı',
        emptyHistory: 'Diaqnostika tarixçəsi boşdur.',
        openDiagnosticError: 'Diaqnostikanı açmaq mümkün olmadı',
        user: 'SİZ',
        cloudConnected: 'Bulud modeli qoşulub',
        demoMode: 'Demo rejimi · API tənzimlənməyib',
        serverOffline: 'Serverlə əlaqə yoxdur',
        serverUnavailable: 'Server əlçatan deyil',
        serverError: 'Server xətası',
        noReply: 'AI-dan cavab yoxdur.'
    }
};

// =====================================================
// LANGUAGE HELPERS
// =====================================================

function currentLanguage() {
    const selected = language && language.value
        ? String(language.value).toLowerCase().trim()
        : 'ru';
    return Object.prototype.hasOwnProperty.call(translations, selected)
        ? selected
        : 'ru';
}

function t(key) {
    const lang = currentLanguage();
    return translations[lang][key] || translations.ru[key] || key;
}

function restoreLanguage() {
    if (!language) return;

    const saved = localStorage.getItem(LANGUAGE_KEY);

    if (['ru', 'en', 'az'].includes(saved)) {
        language.value = saved;
    } else {
        localStorage.setItem(
            LANGUAGE_KEY,
            language.value || 'ru'
        );
    }
}

function applyTranslations() {
    const lang = currentLanguage();

    document.documentElement.lang = lang;

    document.querySelectorAll('[data-i18n]').forEach(element => {
        // These containers are populated dynamically by the application.
        // Replacing their text during a language switch/startup destroys
        // the rendered records or diagnostic results.
        const dynamicContainers = [
            'diagnostics-list',
            'dashboard-summary',
            'ai-report',
            'report-content'
        ];

        if (
            dynamicContainers.includes(element.id) &&
            !element.classList.contains('empty-state')
        ) {
            return;
        }

        const key = element.dataset.i18n;
        if (translations[lang][key]) {
            element.textContent = translations[lang][key];
        }
    });

    document.querySelectorAll('[data-i18n-placeholder]').forEach(element => {
        const key = element.dataset.i18nPlaceholder;
        if (translations[lang][key]) {
            element.placeholder = translations[lang][key];
        }
    });

    document.querySelectorAll('[data-i18n-title]').forEach(element => {
        const key = element.dataset.i18nTitle;
        if (translations[lang][key]) {
            element.title = translations[lang][key];
        }
    });

    updatePageTitle();
    renderChatList();

    if (diagnosticsHistoryItems !== null) {
        renderDiagnosticsHistory(diagnosticsHistoryItems);
    }

    if (latestAnalysis) {
        displayAnalysis(latestAnalysis);
    }
    if (latestFinancialAudit) renderFinancialAudit(latestFinancialAudit);

    updateSelectedDiagnostic(
        selectedDiagnosticId
            ? { id: selectedDiagnosticId, file_name: null }
            : null
    );
}

// =====================================================
// CHAT TITLE LOCALIZATION
// =====================================================

// Translate only known standard titles.
// User-created titles are never changed.

function getLocalizedChatTitle(chat) {
    const title = String(chat.title || '').trim();

    const standardTitles = {
        'Новый диалог': 'newChatName',
        'Новый чат': 'newChatName',
        'New chat': 'newChatName',
        'Yeni söhbət': 'newChatName',

        'Основной диалог': 'mainChat',
        'Main chat': 'mainChat',
        'Əsas söhbət': 'mainChat',

        'Тестовый чат': 'testChat',
        'Test chat': 'testChat',
        'Test söhbəti': 'testChat'
    };

    if (String(chat.id) === 'default') {
        return t('mainChat');
    }

    const key = standardTitles[title];

    return key ? t(key) : (title || t('newChatName'));
}

// =====================================================
// NAVIGATION
// =====================================================

const pageTitles = {
    dashboard: 'dashboard',
    analysis: 'dataAnalysis',
    diagnostics: 'diagnostics',
    analyst: 'aiAnalyst',
    reports: 'reports',
    'financial-audit': 'financialAudit'
};

function updatePageTitle() {
    const title = document.getElementById('page-title');
    const name = document.getElementById('page-name');

    if (title) {
        title.textContent = t(pageTitles[activePage] || 'dashboard');
    }

    if (name) {
        name.textContent = t(pageTitles[activePage] || 'dashboard').toUpperCase();
    }
}

function openPage(pageName) {
    const allowedPages = ['dashboard', 'analysis', 'diagnostics', 'analyst', 'financial-audit', 'reports'];
    activePage = allowedPages.includes(pageName) ? pageName : 'dashboard';
    localStorage.setItem('dataself_active_page', activePage);

    document.querySelectorAll('.page').forEach(page => {
        page.classList.remove('active');
    });

    document.querySelectorAll('.nav-item').forEach(button => {
        button.classList.toggle(
            'active',
            button.dataset.page === pageName
        );
    });

    const page = document.getElementById('page-' + pageName);

    if (page) {
        page.classList.add('active');
    }

    updatePageTitle();
    if (pageName === 'financial-audit') loadFinancialAuditHistory();
}

document.querySelectorAll('[data-page]').forEach(button => {
    button.addEventListener('click', () => {
        openPage(button.dataset.page);
    });
});

// =====================================================
// TEXT RENDERING
// =====================================================

function renderText(element, text) {
    const lines = String(text || '').split('\n');

    function addInline(container, line) {
        line.split(/(\*\*.*?\*\*|`[^`]+`)/g).forEach(part => {
            if (part.startsWith('**') && part.endsWith('**')) {
                const strong = document.createElement('strong');
                strong.textContent = part.slice(2, -2);
                container.appendChild(strong);
            } else if (part.startsWith('`') && part.endsWith('`')) {
                const code = document.createElement('code');
                code.textContent = part.slice(1, -1);
                container.appendChild(code);
            } else {
                container.appendChild(document.createTextNode(part));
            }
        });
    }

    let list = null;

    lines.forEach(line => {
        const value = line.trim();

        if (!value) {
            list = null;
            return;
        }

        if (/^---+$/.test(value)) {
            list = null;
            element.appendChild(document.createElement('hr'));
            return;
        }

        if (/^#{1,3}\s/.test(value)) {
            list = null;

            const level = Math.min(
                value.match(/^#+/)[0].length + 2,
                4
            );

            const heading = document.createElement('h' + level);

            addInline(
                heading,
                value.replace(/^#{1,3}\s/, '')
            );

            element.appendChild(heading);
            return;
        }

        if (/^\d+\.\s/.test(value)) {
            if (!list || list.tagName !== 'OL') {
                list = document.createElement('ol');
                element.appendChild(list);
            }

            const item = document.createElement('li');
            addInline(item, value.replace(/^\d+\.\s/, ''));
            list.appendChild(item);
            return;
        }

        if (/^[-*]\s/.test(value)) {
            if (!list || list.tagName !== 'UL') {
                list = document.createElement('ul');
                element.appendChild(list);
            }

            const item = document.createElement('li');
            addInline(item, value.slice(2));
            list.appendChild(item);
            return;
        }

        list = null;

        const paragraph = document.createElement('p');
        addInline(paragraph, value);
        element.appendChild(paragraph);
    });
}

// =====================================================
// CHAT DISPLAY
// =====================================================

function showWelcome(title = t('chatWelcome')) {
    if (!area) return;

    area.innerHTML = '';

    const welcome = document.createElement('div');
    welcome.className = 'welcome';

    const heading = document.createElement('h3');
    heading.textContent = title;

    const description = document.createElement('p');
    description.textContent = t('howCanHelp');

    const sample = document.createElement('button');
    sample.className = 'sample';
    sample.textContent = t('sampleOracle');

    sample.addEventListener('click', () => {
        if (input) {
            input.value = sample.textContent;
            input.focus();
        }
    });

    welcome.append(heading, description, sample);
    area.appendChild(welcome);
}

function add(role, text) {
    if (!area) return;

    const welcome = area.querySelector('.welcome');
    if (welcome) welcome.remove();

    const message = document.createElement('div');
    message.className = 'msg ' + role;

    const heading = document.createElement('div');
    heading.className = 'who';

    heading.textContent = role === 'user'
        ? t('user')
        : 'DATASELF AI';

    const content = document.createElement('div');
    renderText(content, text);

    message.append(heading, content);
    area.appendChild(message);

    area.scrollTop = area.scrollHeight;
}

// =====================================================
// CHAT LIST
// =====================================================

async function loadChats() {
    const container = document.getElementById('chat-list');
    if (!container) return;

    try {
        const response = await fetch('/api/chats');

        if (!response.ok) {
            throw new Error(t('chatsError'));
        }

        const data = await response.json();

        chats = data.chats || [];

        renderChatList();

    } catch (error) {
        console.error('Chats error:', error);
        container.textContent = t('chatsError');
    }
}

function renderChatList() {
    const container = document.getElementById('chat-list');
    if (!container) return;

    container.innerHTML = '';

    if (!chats.length) {
        container.textContent = t('noChats');
        return;
    }

    chats.forEach(chat => {
        const button = document.createElement('button');

        button.type = 'button';
        button.className = 'chat-list-item';

        if (chat.id === currentChatId) {
            button.classList.add('active');
        }

        const title = getLocalizedChatTitle(chat);

        button.textContent = title;
        button.title = title;

        button.addEventListener('click', () => {
            selectChat(chat.id);
        });

        container.appendChild(button);
    });
}

// =====================================================
// CREATE CHAT
// =====================================================

async function createChat() {
    try {
        const response = await fetch('/api/chats', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                title: t('newChatName')
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || t('createChatError'));
        }

        currentChatId = data.chat_id;
        selectedDiagnosticId = null;
        localStorage.removeItem('dataself_selected_diagnostic');

        await loadChats();

        showWelcome(t('newChatName'));
        updateSelectedDiagnostic(null);
        openPage('analyst');

        if (input) input.focus();

    } catch (error) {
        alert(error.message);
    }
}

const newChatButton = document.getElementById('new-chat');

if (newChatButton) {
    newChatButton.addEventListener('click', createChat);
}

// =====================================================
// SELECT CHAT
// =====================================================

async function selectChat(chatId) {
    currentChatId = chatId;
    selectedDiagnosticId = null;
    localStorage.removeItem('dataself_selected_diagnostic');

    renderChatList();
    updateSelectedDiagnostic(null);

    await loadChatMessages(chatId);
    openPage('analyst');
}

async function loadChatMessages(chatId) {
    if (!area) return;

    area.innerHTML = '';

    const loading = document.createElement('div');
    loading.className = 'welcome';
    loading.textContent = t('loadingMessages');

    area.appendChild(loading);

    try {
        const response = await fetch(
            `/api/chats/${encodeURIComponent(chatId)}/messages`
        );

        if (!response.ok) {
            throw new Error(t('messagesError'));
        }

        const data = await response.json();
        const messages = data.messages || [];

        area.innerHTML = '';

        if (!messages.length) {
            showWelcome(t('newChatName'));
            return;
        }

        messages.forEach(message => {
            add(message.role, message.content);
        });

    } catch (error) {
        console.error('Messages error:', error);
        showWelcome(t('historyError'));
    }
}

// =====================================================
// SEND MESSAGE
// =====================================================

const chatForm = document.getElementById('form');

if (chatForm) {
    chatForm.addEventListener('submit', async event => {
        event.preventDefault();

        const message = input ? input.value.trim() : '';

        if (!message) return;

        input.value = '';
        add('user', message);

        const sendButton = document.getElementById('send');

        if (sendButton) {
            sendButton.disabled = true;
        }

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message,
                    language: currentLanguage(),
                    chat_id: currentChatId,
                    diagnostic_id: selectedDiagnosticId
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail || data.error || t('serverError')
                );
            }

            add('assistant', data.reply || t('noReply'));

            await loadChats();

        } catch (error) {
            add(
                'assistant',
                t('serverError') + ': ' + error.message
            );

        } finally {
            if (sendButton) sendButton.disabled = false;
            if (input) input.focus();
        }
    });
}

// =====================================================
// SAMPLE QUESTIONS
// =====================================================

document.querySelectorAll('.sample').forEach(button => {
    button.addEventListener('click', () => {
        if (!input) return;

        input.value = button.textContent.trim();
        input.focus();
    });
});

// =====================================================
// SYSTEM STATUS
// =====================================================

async function loadStatus() {
    const element = document.getElementById('status');
    if (!element) return;

    try {
        const response = await fetch('/api/status');

        if (!response.ok) {
            throw new Error(t('serverUnavailable'));
        }

        const data = await response.json();

        element.textContent = data.cloud_ai_configured
            ? t('cloudConnected')
            : t('demoMode');

    } catch (error) {
        element.textContent = t('serverOffline');
    }
}

// =====================================================
// FILE UPLOAD
// =====================================================

const fileInput = document.getElementById('file-input');
const analyzeButton = document.getElementById('analyze-button');

if (fileInput) {
    fileInput.addEventListener('change', () => {
        const file = fileInput.files && fileInput.files[0];

        const selected = document.getElementById('selected-file');
        const status = document.getElementById('upload-status');

        if (selected) {
            selected.textContent = file
                ? file.name
                : t('fileNotSelected');
        }

        if (analyzeButton) {
            analyzeButton.disabled = !file;
        }

        if (status) status.textContent = '';
    });
}

if (analyzeButton) {
    analyzeButton.addEventListener('click', analyzeFile);
}

async function analyzeFile() {
    if (!fileInput || !fileInput.files || !fileInput.files[0]) {
        return;
    }

    const file = fileInput.files[0];

    const extension = file.name.split('.').pop().toLowerCase();
    const status = document.getElementById('upload-status');

    if (!['csv', 'xlsx'].includes(extension)) {
        alert(t('supportedOnly'));
        return;
    }

    if (file.size > 20 * 1024 * 1024) {
        alert(t('fileTooLarge'));
        return;
    }

    if (analyzeButton) analyzeButton.disabled = true;
    if (status) status.textContent = t('analyzingFile');

    const formData = new FormData();

    formData.append('file', file);
    formData.append('language', currentLanguage());

    try {
        const response = await fetch('/api/diagnostics/file', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || data.message || t('analysisError')
            );
        }

        if (data.status !== 'success') {
            throw new Error(data.message || t('analysisNotDone'));
        }

        latestAnalysis = data;
        selectedDiagnosticId = data.diagnostic_id || null;
        if (selectedDiagnosticId !== null) {
            localStorage.setItem('dataself_selected_diagnostic', String(selectedDiagnosticId));
        } else {
            localStorage.removeItem('dataself_selected_diagnostic');
        }

        displayAnalysis(data);

        updateSelectedDiagnostic({
            id: selectedDiagnosticId,
            file_name: data.file_name
        });

        await loadDiagnosticsHistory();

        if (status) {
            status.textContent = t('analysisComplete');
        }

      openPage('analysis');

    } catch (error) {
        if (status) {
            status.textContent =
                t('analysisError') + ': ' + error.message;
        }

    } finally {
        if (analyzeButton) analyzeButton.disabled = false;
    }
}

// =====================================================
// FINANCIAL AUDITOR MODULE
// =====================================================
const auditFileInput = document.getElementById('audit-file-input');
const auditRunButton = document.getElementById('audit-run-button');
if (auditFileInput) {
    auditFileInput.addEventListener('change', () => {
        const file = auditFileInput.files && auditFileInput.files[0];
        const label = document.getElementById('audit-selected-file');
        if (label) label.textContent = file ? file.name : t('fileNotSelected');
        if (auditRunButton) auditRunButton.disabled = !file;
        const status = document.getElementById('audit-status');
        if (status) status.textContent = '';
    });
}
if (auditRunButton) auditRunButton.addEventListener('click', runFinancialAudit);

async function runFinancialAudit() {
    const file = auditFileInput && auditFileInput.files && auditFileInput.files[0];
    if (!file) return;
    const ext = file.name.split('.').pop().toLowerCase();
    const status = document.getElementById('audit-status');
    if (!['csv', 'xlsx'].includes(ext)) { alert(t('supportedOnly')); return; }
    if (file.size > 20 * 1024 * 1024) { alert(t('fileTooLarge')); return; }
    auditRunButton.disabled = true;
    if (status) status.textContent = t('auditRunning');
    const body = new FormData();
    body.append('file', file);
    body.append('language', currentLanguage());
    try {
        const response = await fetch('/api/financial-audit/file', {method:'POST', body});
        const data = await response.json();
        if (!response.ok || data.status !== 'success') throw new Error(data.detail || data.message || t('auditError'));
        latestFinancialAudit = data;
        renderFinancialAudit(data);
        await loadFinancialAuditHistory();
        if (status) status.textContent = t('auditDone');
    } catch (error) {
        if (status) status.textContent = t('auditError') + ': ' + error.message;
    } finally { auditRunButton.disabled = false; }
}

async function loadFinancialAuditHistory() {
    const target = document.getElementById('audit-history');
    if (!target) return;
    try {
        const response = await fetch('/api/financial-audit/history');
        if (!response.ok) throw new Error('history');
        const data = await response.json();
        target.replaceChildren();
        if (!data.history || !data.history.length) { target.textContent = t('auditHistoryEmpty'); return; }
        data.history.forEach(item => {
            const row = document.createElement('p');
            row.textContent = `${item.created_at} · ${item.file_name} · ${item.total_rows} · ${item.findings_count}`;
            target.appendChild(row);
        });
    } catch (_) { target.textContent = t('auditHistoryEmpty'); }
}

function renderFinancialAudit(data) {
    const results = document.getElementById('audit-results');
    results.hidden = false;
    const counts = data.severity_counts || {};
    document.getElementById('audit-records').textContent = data.total_rows ?? 0;
    document.getElementById('audit-findings').textContent = data.findings_count ?? 0;
    document.getElementById('audit-critical').textContent = counts.critical ?? 0;
    document.getElementById('audit-warnings').textContent = counts.warning ?? 0;
    document.getElementById('audit-file-name').textContent = data.file_name || '';
    const explanation = document.getElementById('audit-ai-explanation');
    if (explanation) explanation.textContent = data.ai_explanation || data.message || '';
    const list = document.getElementById('audit-findings-list');
    list.replaceChildren();
    renderCorrectionProposals(data);
    if (!data.findings || !data.findings.length) {
        list.textContent = t('auditNoFindings');
        return;
    }
    data.findings.forEach(item => {
        const card = document.createElement('article');
        card.className = 'audit-finding';
        const heading = document.createElement('h4');
        const ruleKeys = {duplicate_invoice:'ruleDuplicateInvoice', duplicate_tx:'ruleDuplicateTx', zero:'ruleZero', negative:'ruleNegative', overdue:'ruleOverdue', bad_amount:'ruleBadAmount', missing_amount:'ruleMissingAmount'};
        heading.textContent = t(ruleKeys[item.rule] || '') || item.title || t('detectedProblem');
        const severity = document.createElement('span');
        severity.className = 'audit-severity ' + (item.severity || 'info');
        severity.textContent = item.severity === 'critical' ? t('auditCritical') : item.severity === 'warning' ? t('auditWarning') : t('auditInfo');
        const evidence = document.createElement('p');
        evidence.textContent = t('auditRows') + ': ' + ((item.rows || []).join(', ') || '—') + ' · ' + (item.row_count || 0);
        const details = document.createElement('p');
        details.textContent = item.details || t('auditRecommendation');
        card.append(heading, severity, evidence, details);
        list.appendChild(card);
    });
}

function renderCorrectionProposals(data) {
    const host = document.getElementById('audit-corrections');
    if (!host) return;
    host.replaceChildren();
    const title = document.createElement('h3');
    title.textContent = t('auditCorrectionTitle');
    const intro = document.createElement('p');
    intro.textContent = t('auditCorrectionIntro');
    host.append(title, intro);
    const proposals = data.correction_proposals || [];
    if (!proposals.length) {
        const empty = document.createElement('p');
        empty.textContent = t('auditNoCorrections');
        host.appendChild(empty);
        return;
    }
    proposals.forEach(item => {
        const label = document.createElement('label');
        label.className = 'correction-proposal';
        const checkbox = document.createElement('input');
        checkbox.type = 'checkbox';
        checkbox.value = item.id;
        const text = document.createElement('span');
        text.textContent = `Row ${item.row} · ${item.column}: ${t('auditOldValue')} "${item.old_value}" → ${t('auditNewValue')} "${item.new_value}". ${item.reason}`;
        label.append(checkbox, text);
        host.appendChild(label);
    });
    const approve = document.createElement('button');
    approve.type = 'button';
    approve.textContent = t('auditApprove');
    approve.addEventListener('click', approveSelectedCorrections);
    host.appendChild(approve);
}

async function approveSelectedCorrections() {
    if (!latestFinancialAudit || !latestFinancialAudit.audit_id) return;
    const host = document.getElementById('audit-corrections');
    const selected = [...host.querySelectorAll('input[type="checkbox"]:checked')].map(x => x.value);
    const status = document.getElementById('audit-status');
    if (!selected.length) { if (status) status.textContent = t('auditNoSelection'); return; }
    if (!window.confirm(t('auditConfirm'))) return;
    try {
        const response = await fetch('/api/financial-audit/approve-corrections', {
            method: 'POST', headers: {'Content-Type':'application/json'},
            body: JSON.stringify({audit_id: latestFinancialAudit.audit_id, proposal_ids: selected})
        });
        if (!response.ok) throw new Error(await response.text());
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `DataSelf_AI_corrected_${(latestFinancialAudit.file_name || 'audit').replace(/\.(xlsx|csv)$/i, '')}.xlsx`;
        document.body.appendChild(link); link.click(); link.remove();
        URL.revokeObjectURL(url);
        if (status) status.textContent = t('auditApplied');
    } catch (error) {
        if (status) status.textContent = t('auditCorrectionError') + ' ' + error.message;
    }
}

// =====================================================
// DISPLAY ANALYSIS
// =====================================================

function displayAnalysis(data) {
    const analysis = data.analysis || {};

    const diagnostics = Array.isArray(data.diagnostics)
        ? data.diagnostics
        : [];

    const critical = diagnostics.filter(
        item => item.severity === 'critical'
    ).length;

    const warning = diagnostics.filter(
        item => item.severity === 'warning'
    ).length;

    const rows =
        analysis.total_rows ??
        analysis.row_count ??
        analysis.rows_count ??
        '—';

    const setText = (id, value) => {
        const element = document.getElementById(id);
        if (element) element.textContent = value;
    };

    setText('stat-rows', rows);
    setText('stat-issues', diagnostics.length);
    setText('stat-critical', critical);
    setText('stat-warning', warning);

    const results = document.getElementById('analysis-results');

    if (results) results.hidden = false;

    setText(
        'analysis-meta',
        t('file') + ': ' + (data.file_name || t('unknown'))
    );

    displayAnalysisTable(analysis);
    displayDiagnostics(diagnostics);
    displayAIReport(data.ai_analysis);

    displayDashboardSummary(
        data,
        rows,
        diagnostics.length
    );

    displayReport(
        data,
        diagnostics,
        critical,
        warning
    );
}

// =====================================================
// ANALYSIS TABLE
// =====================================================

function displayAnalysisTable(analysis) {
    const container = document.getElementById('results-table');
    if (!container) return;

    container.innerHTML = '';

    const entries = Object.entries(analysis || {});

    if (!entries.length) {
        container.textContent = t('noAnalysisData');
        return;
    }

    const table = document.createElement('table');
    const body = document.createElement('tbody');

    const analysisLabels = {
        ru: {
            status: 'Статус', total_rows: 'Всего строк',
            total_columns: 'Всего столбцов', columns: 'Столбцы',
            empty_values: 'Пустые значения по столбцам',
            duplicate_rows: 'Повторяющиеся строки',
            inconsistent_rows: 'Строки с нарушенной структурой',
            negative_values: 'Отрицательные значения',
            numeric_columns: 'Числовые столбцы',
            zero_values: 'Нулевые значения'
        },
        en: {
            status: 'Status', total_rows: 'Total rows',
            total_columns: 'Total columns', columns: 'Columns',
            empty_values: 'Empty values by column',
            duplicate_rows: 'Duplicate rows',
            inconsistent_rows: 'Structurally inconsistent rows',
            negative_values: 'Negative values',
            numeric_columns: 'Numeric columns',
            zero_values: 'Zero values'
        },
        az: {
            status: 'Status', total_rows: 'Ümumi sətirlər',
            total_columns: 'Ümumi sütunlar', columns: 'Sütunlar',
            empty_values: 'Sütunlar üzrə boş dəyərlər',
            duplicate_rows: 'Təkrarlanan sətirlər',
            inconsistent_rows: 'Strukturu uyğun olmayan sətirlər',
            negative_values: 'Mənfi dəyərlər',
            numeric_columns: 'Rəqəmsal sütunlar',
            zero_values: 'Sıfır dəyərlər'
        }
    };
    const labels = analysisLabels[currentLanguage()] || analysisLabels.ru;

    entries.forEach(([key, value]) => {
        const row = document.createElement('tr');

        const heading = document.createElement('th');
        const result = document.createElement('td');

        heading.textContent = labels[key] || key;

        result.textContent =
            typeof value === 'object' && value !== null
                ? JSON.stringify(value)
                : String(value);

        row.append(heading, result);
        body.appendChild(row);
    });

    table.appendChild(body);
    container.appendChild(table);
}

// =====================================================
// DIAGNOSTICS DISPLAY
// =====================================================

function getLocalizedDiagnosticMessage(issue) {
    const lang = currentLanguage();
    const column = String(issue.column || '');
    const value = String(issue.value ?? '');
    const count = Number(issue.count || 0);

    const aliases = {
        missing: 'missing_values',
        missing_value: 'missing_values',
        null_values: 'missing_values',
        duplicates: 'duplicate_rows',
        duplicate: 'duplicate_rows',
        negative: 'negative_value',
        zero: 'zero_value',
        duplicate_invoices: 'duplicate_invoice',
        invoice_mismatch: 'invoice_amount_mismatch'
    };

    let type = String(issue.type || '').toLowerCase();
    type = aliases[type] || type;

    // Older records may have been saved without a stable diagnostic type.
    // Infer only from known message patterns; never display a foreign-language
    // message when a recognized diagnostic can be rendered from structured data.
    const original = String(issue.message || '');
    if (!type || ![
        'missing_values', 'duplicate_rows', 'negative_value', 'zero_value',
        'duplicate_invoice', 'invoice_amount_mismatch'
    ].includes(type)) {
        if (/missing values|boş dəyərlər|пропуск|пуст(ые|ых) значен/i.test(original)) {
            type = 'missing_values';
        } else if (/duplicate|təkrarlanan|дубликат|повторяющ/i.test(original)) {
            type = 'duplicate_rows';
        } else if (/negative value|mənfi|отрицательн/i.test(original)) {
            type = 'negative_value';
        } else if (/zero amount|sıfır məbləğ|нулев/i.test(original)) {
            type = 'zero_value';
        } else if (/exact duplicate invoice|dəqiq təkrar|дубликат сч[её]та/i.test(original)) {
            type = 'duplicate_invoice';
        } else if (/different amounts|fərqli məbləğ|разные суммы/i.test(original)) {
            type = 'invoice_amount_mismatch';
        }
    }

    const messages = {
        ru: {
            missing_values: `В колонке ${column} обнаружены пропуски`,
            duplicate_rows: `Обнаружено повторяющихся строк: ${count}`,
            negative_value: `Обнаружено отрицательное значение ${value} в колонке ${column}`,
            zero_value: `Обнаружена нулевая сумма в колонке ${column}`,
            duplicate_invoice: 'Обнаружен точный дубликат счёта',
            invoice_amount_mismatch: 'У одного номера счёта обнаружены разные суммы'
        },
        en: {
            missing_values: `Missing values detected in column ${column}`,
            duplicate_rows: `Duplicate rows detected: ${count}`,
            negative_value: `Negative value ${value} detected in column ${column}`,
            zero_value: `Zero amount detected in column ${column}`,
            duplicate_invoice: 'An exact duplicate invoice was detected',
            invoice_amount_mismatch: 'Different amounts were found for the same invoice number'
        },
        az: {
            missing_values: `${column} sütununda boş dəyərlər aşkar edildi`,
            duplicate_rows: `Təkrarlanan sətirlərin sayı: ${count}`,
            negative_value: `${column} sütununda mənfi ${value} dəyəri aşkar edildi`,
            zero_value: `${column} sütununda sıfır məbləğ aşkar edildi`,
            duplicate_invoice: 'Fakturanın dəqiq təkrarı aşkar edildi',
            invoice_amount_mismatch: 'Eyni faktura nömrəsi üçün fərqli məbləğlər aşkar edildi'
        }
    };

    const labels = {
        ru: {
            missing_values: 'Пропущенные значения', duplicate_rows: 'Повторяющиеся строки',
            negative_value: 'Отрицательное значение', zero_value: 'Нулевая сумма',
            duplicate_invoice: 'Дубликат счёта', invoice_amount_mismatch: 'Несовпадение суммы счёта'
        },
        en: {
            missing_values: 'Missing values', duplicate_rows: 'Duplicate rows',
            negative_value: 'Negative value', zero_value: 'Zero amount',
            duplicate_invoice: 'Duplicate invoice', invoice_amount_mismatch: 'Invoice amount mismatch'
        },
        az: {
            missing_values: 'Boş dəyərlər', duplicate_rows: 'Təkrarlanan sətirlər',
            negative_value: 'Mənfi dəyər', zero_value: 'Sıfır məbləğ',
            duplicate_invoice: 'Təkrar faktura', invoice_amount_mismatch: 'Faktura məbləğində uyğunsuzluq'
        }
    };

    return {
        message: messages[lang]?.[type] || original || t('detectedProblem'),
        label: labels[lang]?.[type] || type || t('unspecified')
    };
}

function displayDiagnostics(diagnostics) {
    const container = document.getElementById('diagnostics-list');
    if (!container) return;

    container.innerHTML = '';

    if (!diagnostics || !diagnostics.length) {
        container.textContent = t('noProblems');
        container.classList.add('empty-state');
        return;
    }

    container.classList.remove('empty-state');

    diagnostics.forEach(issue => {
        const item = document.createElement('div');
        item.className = 'diagnostic-item';

        const severity = document.createElement('span');

        severity.className =
            'severity ' + (issue.severity || 'warning');

        severity.textContent =
            issue.severity === 'critical'
                ? t('critical')
                : t('warning');

        const message = document.createElement('p');

        const localized = getLocalizedDiagnosticMessage(issue);
        message.textContent = localized.message;

        const details = document.createElement('small');

        details.style.color = '#91a0ba';
        details.textContent = localized.label;

        item.append(severity, message, details);
        container.appendChild(item);
    });
}

// =====================================================
// AI REPORT
// =====================================================

function displayAIReport(report) {
    const container = document.getElementById('ai-report');
    if (!container) return;

    container.innerHTML = '';

    if (!report) {
        container.textContent = t('aiReportMissing');
        container.classList.add('empty-state');
        return;
    }

    container.classList.remove('empty-state');

    const content = document.createElement('div');

    renderText(content, report);

    container.appendChild(content);
}

// =====================================================
// DASHBOARD SUMMARY
// =====================================================

function displayDashboardSummary(data, rows, issues) {
    const container = document.getElementById('dashboard-summary');
    if (!container) return;

    container.classList.remove('empty-state');
    container.innerHTML = '';

    const file = document.createElement('p');

    file.textContent =
        t('file') + ': ' + (data.file_name || t('unknown'));

    const rowCount = document.createElement('p');

    rowCount.textContent = t('rows') + ': ' + rows;

    const issueCount = document.createElement('p');

    issueCount.textContent = t('problems') + ': ' + issues;

    container.append(file, rowCount, issueCount);
}

// =====================================================
// REPORTS
// =====================================================

function displayReport(data, diagnostics, critical, warning) {
    const container = document.getElementById('report-content');
    if (!container) return;

    container.innerHTML = '';
    container.classList.remove('empty-state');

    const title = document.createElement('h3');
    title.textContent = t('reportTitle');

    const filename = document.createElement('p');

    filename.textContent =
        t('file') + ': ' + (data.file_name || t('unknown'));

    const total = document.createElement('p');

    total.textContent =
        t('totalProblems') + ': ' + diagnostics.length;

    const criticalText = document.createElement('p');

    criticalText.textContent =
        t('critical') + ': ' + critical;

    const warningText = document.createElement('p');

    warningText.textContent =
        t('warning') + ': ' + warning;

    container.append(
        title,
        filename,
        total,
        criticalText,
        warningText
    );
}

// =====================================================
// SELECTED DIAGNOSTIC
// =====================================================

function updateSelectedDiagnostic(diagnostic) {
    const name = document.getElementById(
        'selected-diagnostic-name'
    );

    if (!name) return;

    if (!diagnostic) {
        name.textContent = t('notSelected');
        return;
    }

    if (diagnostic.file_name) {
        name.textContent = diagnostic.file_name;
        return;
    }

    name.textContent =
        t('latestDiagnostic') + ' #' + (diagnostic.id || '');
}

// =====================================================
// DIAGNOSTICS HISTORY
// =====================================================

async function loadDiagnosticsHistory() {
    const container = document.getElementById('diagnostics-history');
    if (!container) return;

    try {
        const response = await fetch('/api/diagnostics/history');

        if (!response.ok) {
            throw new Error(t('loadingHistoryError'));
        }

        const result = await response.json();

        diagnosticsHistoryItems = Array.isArray(result.diagnostics)
            ? result.diagnostics
            : [];

        renderDiagnosticsHistory(diagnosticsHistoryItems);

    } catch (error) {
        console.error('Diagnostics history error:', error);
        container.textContent = t('loadingHistoryError');
    }
}

function renderDiagnosticsHistory(items) {
    const container = document.getElementById('diagnostics-history');
    if (!container) return;

    container.innerHTML = '';

    if (!items.length) {
        container.textContent = t('emptyHistory');
        container.classList.add('empty-state');
        return;
    }

    container.classList.remove('empty-state');

    items.forEach(item => {
        const button = document.createElement('button');

        button.type = 'button';
        button.className = 'diagnostic-history-item';

        button.classList.toggle(
            'active',
            Number(item.id) === Number(selectedDiagnosticId)
        );

        const title = document.createElement('strong');

        title.textContent = item.file_name || t('unknown');

        const date = document.createElement('small');

        date.textContent = item.created_at || '';

        button.append(title, date);

        button.addEventListener('click', () => {
            openDiagnostic(item.id);
        });

        container.appendChild(button);
    });
}

async function openDiagnostic(diagnosticId, navigate = true) {
    try {
        const response = await fetch(
            `/api/diagnostics/history/${encodeURIComponent(diagnosticId)}?language=${encodeURIComponent(currentLanguage())}`
        );

        if (!response.ok) {
            throw new Error(t('openDiagnosticError'));
        }

        const diagnostic = await response.json();

        selectedDiagnosticId = diagnostic.id;
        localStorage.setItem(
            'dataself_selected_diagnostic',
            String(diagnostic.id)
        );

        updateSelectedDiagnostic(diagnostic);

        const issues = Array.isArray(diagnostic.data)
            ? diagnostic.data
            : [];

        latestAnalysis = {
            file_name: diagnostic.file_name,
            analysis: diagnostic.analysis || null,
            diagnostics: issues,
            ai_analysis: diagnostic.ai_analysis || null
        };

        displayDiagnostics(issues);
        displayAIReport(diagnostic.ai_analysis);

        if (diagnostic.analysis) {
            displayAnalysis(latestAnalysis);
        } else {
            displayAnalysisTable(null);
        }

        await loadDiagnosticsHistory();

        if (navigate) {
            openPage('diagnostics');
        }

    } catch (error) {
        console.error('Open diagnostic error:', error);
        if (navigate) alert(error.message);
    }
}

// =====================================================
// LANGUAGE CHANGE
// =====================================================

if (language) {
    language.addEventListener('change', () => {
        localStorage.setItem(
            LANGUAGE_KEY,
            currentLanguage()
        );

        applyTranslations();

        if (area && !area.querySelector('.msg')) {
            showWelcome();
        }

        // Re-render chat names and the selected saved diagnostic in the new language.
        renderChatList();
        if (selectedDiagnosticId) {
            openDiagnostic(selectedDiagnosticId, false);
        }
    });
}

// =====================================================
// START APPLICATION
// =====================================================

async function start() {
    restoreLanguage();
    openPage(activePage);
    applyTranslations();

    showWelcome();

    await loadChats();
    await loadDiagnosticsHistory();

    const savedDiagnosticId = localStorage.getItem(
        'dataself_selected_diagnostic'
    );
    if (savedDiagnosticId) {
        await openDiagnostic(savedDiagnosticId, false);
    }

    await loadChatMessages(currentChatId);
    await loadStatus();

    applyTranslations();
}

start();
