#define MyAppName "MiniNotes"
#define MyAppVersion "1.5.4"
#define MyAppPublisher "shimi amos"
#define MyAppExeName "MiniNotes.exe"

[Setup]
AppId={{B8D1F70D-3E4D-4C8A-9F4A-7C3A2D8E1F50}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\MiniNotes
DefaultGroupName=MiniNotes
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=Output
OutputBaseFilename=MiniNotes-Setup
SetupIconFile=mininotes.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
ArchitecturesInstallIn64BitMode=x64
Compression=lzma2
SolidCompression=yes
CloseApplications=yes
RestartApplications=no
CloseApplicationsFilter=MiniNotes.exe
WizardStyle=modern

[Languages]
Name: "he"; MessagesFile: "compiler:Languages\Hebrew.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "ru"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "ar"; MessagesFile: "compiler:Languages\Arabic.isl"
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[CustomMessages]
he.AppLangTitle=בחירת שפת האפליקציה
he.AppLangDescription=בחירת שפה
he.AppLangSubCaption=בחרו את השפה שבה MiniNotes תיפתח בפעם הראשונה:
en.AppLangTitle=Choose the application language
en.AppLangDescription=Choose a language
en.AppLangSubCaption=Select the language MiniNotes should use when it opens for the first time:
ru.AppLangTitle=Выбор языка приложения
ru.AppLangDescription=Выберите язык
ru.AppLangSubCaption=Выберите язык, на котором MiniNotes будет открываться при первом запуске:
ar.AppLangTitle=اختيار لغة التطبيق
ar.AppLangDescription=اختر اللغة
ar.AppLangSubCaption=اختر اللغة التي ستستخدمها MiniNotes عند فتحها لأول مرة:
es.AppLangTitle=Elegir el idioma de la aplicación
es.AppLangDescription=Elige un idioma
es.AppLangSubCaption=Selecciona el idioma que MiniNotes utilizará al abrirse por primera vez:

[InstallDelete]
; Remove older MiniNotes desktop shortcuts before creating the current one.
Type: files; Name: "{autodesktop}\\MiniNotes*.lnk"

[Files]
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\MiniNotes"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\MiniNotes"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"


[Code]
var
  LanguagePage: TInputOptionWizardPage;

procedure InitializeWizard;
var
  SystemLanguage: string;
  ExistingLanguage: string;
begin
  LanguagePage := CreateInputOptionPage(
    wpSelectDir,
    'MiniNotes language',
    'Choose the application language',
    'Select the language MiniNotes should use when it opens for the first time:',
    True,
    False
  );

  LanguagePage.Add('עברית');
  LanguagePage.Add('English');
  LanguagePage.Add('Русский');
  LanguagePage.Add('العربية');
  LanguagePage.Add('Español');

  SystemLanguage := ActiveLanguage;
  LanguagePage.Caption := CustomMessage('AppLangTitle');
  LanguagePage.Description := CustomMessage('AppLangDescription');
  LanguagePage.SubCaptionLabel.Caption := CustomMessage('AppLangSubCaption');
  LanguagePage.SelectedValueIndex := 1;
  if SystemLanguage = 'he' then
    LanguagePage.SelectedValueIndex := 0
  else if SystemLanguage = 'ru' then
    LanguagePage.SelectedValueIndex := 2
  else if SystemLanguage = 'ar' then
    LanguagePage.SelectedValueIndex := 3
  else if SystemLanguage = 'es' then
    LanguagePage.SelectedValueIndex := 4;

  { Silent updates must preserve the language already selected in the app. }
  if WizardSilent and RegQueryStringValue(
    HKCU, 'Software\\MiniNotes', 'Language', ExistingLanguage
  ) then
  begin
    if ExistingLanguage = 'he' then
      LanguagePage.SelectedValueIndex := 0
    else if ExistingLanguage = 'en' then
      LanguagePage.SelectedValueIndex := 1
    else if ExistingLanguage = 'ru' then
      LanguagePage.SelectedValueIndex := 2
    else if ExistingLanguage = 'ar' then
      LanguagePage.SelectedValueIndex := 3
    else if ExistingLanguage = 'es' then
      LanguagePage.SelectedValueIndex := 4;
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  AppLanguage: string;
begin
  if CurStep = ssPostInstall then
  begin
    case LanguagePage.SelectedValueIndex of
      0: AppLanguage := 'he';
      1: AppLanguage := 'en';
      2: AppLanguage := 'ru';
      3: AppLanguage := 'ar';
      4: AppLanguage := 'es';
    else
      AppLanguage := 'en';
    end;

    RegWriteStringValue(HKCU, 'Software\MiniNotes', 'Language', AppLanguage);
  end;
end;
