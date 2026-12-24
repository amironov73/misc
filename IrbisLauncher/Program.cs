/*
 * Простая запускалка для АРМ Каталогизатор.
 * Занимается тем, что подсовывает Каталогизатору
 * копию INI-файла, не позволяя ему портить его.
 *
 * Рассчитана на .NET 10.0 и выше.
 */

#region Using directives

using System.Diagnostics;
using System.Runtime.InteropServices;
using Microsoft.VisualBasic.FileIO;

#endregion

namespace IrbisLauncher;

static partial class Program
{
    private const string MutexName = "IrbisLauncher";

    #region Win32 stuff

    private const uint MbOk = 0x00000000;
    private const uint MbIconInformation = 0x00000040;
    private const int SwRestore = 9;
    private const int SwShow = 5;

    [LibraryImport
        (
            "user32.dll",
            EntryPoint = "MessageBoxW",
            StringMarshalling = StringMarshalling.Utf16,
            SetLastError = true
        )]
    private static partial int MessageBoxW
        (
            IntPtr hWnd,
            string text,
            string caption,
            uint type
        );

    [LibraryImport ("user32.dll")]
    [return: MarshalAs (UnmanagedType.Bool)]
    private static partial bool AllowSetForegroundWindow (int dwProcessId);

    [LibraryImport ("user32.dll")]
    [return: MarshalAs (UnmanagedType.Bool)]
    private static partial bool SetForegroundWindow (nint hWnd);

    [LibraryImport ("user32.dll")]
    [return: MarshalAs (UnmanagedType.Bool)]
    private static partial bool BringWindowToTop (nint hWnd);

    [LibraryImport ("user32.dll")]
    [return: MarshalAs (UnmanagedType.Bool)]
    private static partial bool ShowWindow (nint hWnd, int nCmdShow);

    [LibraryImport ("user32.dll")]
    [return: MarshalAs (UnmanagedType.Bool)]
    private static partial bool IsIconic (nint hWnd);

    [LibraryImport ("user32.dll")]
    private static partial nint GetForegroundWindow();

    [LibraryImport ("user32.dll")]
    private static partial uint GetWindowThreadProcessId
        (
            nint hWnd,
            out uint lpdwProcessId
        );

    [LibraryImport ("kernel32.dll")]
    private static partial uint GetCurrentThreadId();

    [LibraryImport ("user32.dll")]
    [return: MarshalAs (UnmanagedType.Bool)]
    private static partial bool AttachThreadInput
        (
            uint idAttach,
            uint idAttachTo,
            [MarshalAs (UnmanagedType.Bool)] bool fAttach
        );

    #endregion

    /// <summary>
    /// Показываем сообщение при помощи LibraryImport, а не WinForms,
    /// чтобы не тащить с собой лишних 16 мегабайт рантайма
    /// </summary>
    /// <param name="message"></param>
    private static void ShowMessage
        (
            string message
        )
    {
        _ = MessageBoxW
            (
                IntPtr.Zero,
                message,
                "ИРБИС",
                MbOk | MbIconInformation
            );
    }

    /// <summary>
    ///  The main entry point for the application.
    /// </summary>
    [STAThread]
    static void Main
        (
            string[] args
        )
    {
        using var mutex = new Mutex (false, MutexName);
        bool acquired;
        try
        {
            acquired = mutex.WaitOne (0);
        }
        catch (AbandonedMutexException)
        {
            acquired = true;
        }

        if (!acquired)
        {
            ShowMessage ("Лаунчер уже запущен");
            return;
        }

        try
        {
            Launch (args);
        }
        finally
        {
            mutex.ReleaseMutex();
        }
    }

    private static void Launch
        (
            string[] args
        )
    {
        if (args.Length is < 2 or > 4)
        {
            ShowMessage
                (
                    "Параметры запуска:\r\n\r\n"
                    + "1. Приложение\r\n"
                    + "2. INI-файл\r\n"
                    + "3. Локальная папка Edge\r\n"
                    + "4. Удаленная папка Edge"
                );
            return;
        }

        try
        {
            var exeFile = args[0];
            var originalIniFile = args[1];
            var localEdge = args.Length > 2
                ? args[2]
                : @"C:\irbiswrk\Edge";

            if (string.IsNullOrWhiteSpace (exeFile))
            {
                ShowMessage ("Некорректно задано имя исполняемого файла");
                return;
            }

            if (string.IsNullOrWhiteSpace (originalIniFile))
            {
                ShowMessage ("Некорректно задано имя INI-файла");
                return;
            }

            if (string.IsNullOrWhiteSpace (localEdge))
            {
                ShowMessage ("Некорректно задано расположение локального Edge");
                return;
            }

            if (!File.Exists (exeFile))
            {
                ShowMessage ("Нет EXE-файла: " + exeFile);
                return;
            }

            exeFile = Path.GetFullPath (exeFile);
            var exeFolder = Path.GetDirectoryName (exeFile);
            if (string.IsNullOrEmpty (exeFolder))
            {
                ShowMessage ("Проблема с получением пути к EXE-файлу");
                return;
            }

            var remoteEdge = args.Length > 3
                ? args[3]
                : Path.Combine (exeFolder, "Edge");
            if (string.IsNullOrWhiteSpace (remoteEdge))
            {
                ShowMessage ("Некорректно задано расположение удаленного Edge");
                return;
            }

            if (!File.Exists (originalIniFile))
            {
                ShowMessage ("Нет INI-файла: " + originalIniFile);
                return;
            }

            var tempFolder = Path.Combine (exeFolder, "Temp");
            Directory.CreateDirectory (tempFolder);
            if (!Directory.Exists (tempFolder))
            {
                ShowMessage ("Проблема с созданием временной папки");
                return;
            }

            originalIniFile = Path.GetFullPath (originalIniFile);

            // временный INI-файл нужно создавать именно во временной папке
            // рядом с исполняемым файлом АРМа, потому что в других местах
            // АРМ не принимает INI-файлы
            var temporaryIniFile = Path.Combine
                (
                    tempFolder,
                    Path.GetFileNameWithoutExtension (originalIniFile)
                    + "-"
                    + Guid.NewGuid().ToString ("N")
                    + ".ini"
                );

            // Мы оставляем временный файл на диске,
            // потому что им будет пользоваться АРМ "Каталогизатор"
            // непредсказуемо долго
            File.Copy
                (
                    originalIniFile,
                    temporaryIniFile
                );

            if (!File.Exists (temporaryIniFile))
            {
                ShowMessage ("Проблема с созданием временного INI-файла");
                return;
            }

            // устанавливаем временному INI-файлу дату "мгновение назад",
            // чтобы эти файлы было легко сортировать и удалять старые
            var now = DateTime.UtcNow;
            File.SetCreationTimeUtc (temporaryIniFile, now);
            File.SetLastWriteTimeUtc (temporaryIniFile, now);
            File.SetLastAccessTimeUtc (temporaryIniFile, now);

            Directory.CreateDirectory (localEdge);
            if (!Directory.Exists (localEdge))
            {
                ShowMessage ("Проблема с созданием локальной папки Edge");
                return;
            }

            if (Directory.GetDirectories (localEdge).Length == 0)
            {
                // если локальная копия Edge отсутствует,
                // копируем с удаленного Edge
                if (!Directory.Exists (remoteEdge))
                {
                    ShowMessage ("Проблема с удаленной папкой Edge");
                    return;
                }

                try
                {
                    _ = CopyWithShellUiAsync
                            (
                                sourcePath: remoteEdge,
                                destinationPath: localEdge
                            )
                        .GetAwaiter()
                        .GetResult();
                }
                catch (Exception exception)
                {
                    ShowMessage (exception.Message);
                    return;
                }
            }

            var startInfo = new ProcessStartInfo (exeFile)
                {
                    UseShellExecute = false,
                    WorkingDirectory = exeFolder,
                    ArgumentList =
                    {
                        Path.Combine ("Temp", Path.GetFileName (temporaryIniFile))
                    }
                };

            var process = Process.Start (startInfo);
            if (process is null)
            {
                ShowMessage ("Проблема с запуском файла");
                return;
            }

            BringFocusToTheIrbis (process);

            process.Dispose();

            // не дожидаемся завершения АРМа,
            // потому что это выходит за рамки
            // поставленной перед нами задачи,
            // мы его запустили, дальше пусть работает сам

        }
        catch (Exception ex)
        {
            ShowMessage ("ПРОБЛЕМА: " + ex.Message);
        }
    }

    /// <summary>
    /// Копирование с помощью Проводника Windows.
    /// </summary>
    private static Task<bool> CopyWithShellUiAsync
        (
            string sourcePath,
            string destinationPath
        )
    {
        var tcs = new TaskCompletionSource<bool>
            (
                TaskCreationOptions.RunContinuationsAsynchronously
            );

        var thread = new Thread (() =>
        {
            try
            {
                FileSystem.CopyDirectory
                    (
                        sourceDirectoryName: sourcePath,
                        destinationDirectoryName: destinationPath,
                        showUI: UIOption.AllDialogs,
                        onUserCancel: UICancelOption.ThrowException
                    );

                tcs.SetResult (true);
            }
            catch (OperationCanceledException)
            {
                tcs.SetCanceled();
            }
            catch (Exception ex)
            {
                tcs.SetException (ex);
            }
        });

        thread.IsBackground = true;
        thread.SetApartmentState (ApartmentState.STA);
        thread.Start();

        return tcs.Task;
    }

    private static void BringFocusToTheIrbis
        (
            Process process
        )
    {
        // Разрешаем запущенному процессу забрать фокус,
        // пока наш процесс активен
        _ = AllowSetForegroundWindow (process.Id);

        var window = WaitForMainWindow
            (
                process,
                TimeSpan.FromSeconds (10)
            );
        if (window != 0)
        {
            ForceForeground (window);
        }
    }

    private static nint WaitForMainWindow
        (
            Process process,
            TimeSpan timeout
        )
    {
        try
        {
            process.WaitForInputIdle ((int) timeout.TotalMilliseconds);
        }
        catch (InvalidOperationException)
        {
            // У процесса нет графического интерфейса или он уже завершился
            return 0;
        }

        var sw = Stopwatch.StartNew();
        while (sw.Elapsed < timeout && !process.HasExited)
        {
            process.Refresh();
            if (process.MainWindowHandle != 0)
            {
                return process.MainWindowHandle;
            }

            Thread.Sleep (50);
        }

        return 0;
    }

    private static void ForceForeground
        (
            nint hWnd
        )
    {
        if (hWnd == 0)
        {
            return;
        }

        // Если окно свёрнуто, SetForegroundWindow не разворачивает его сам
        _ = ShowWindow (hWnd, IsIconic(hWnd) ? SwRestore : SwShow);

        if (SetForegroundWindow(hWnd))
        {
            return;
        }

        // Запасной вариант: временно связываем очереди ввода
        var foregroundWindow = GetForegroundWindow();
        var foregroundThread = foregroundWindow != 0
            ? GetWindowThreadProcessId (foregroundWindow, out _)
            : 0;
        var targetThread = GetWindowThreadProcessId (hWnd, out _);
        var currentThread = GetCurrentThreadId();

        var attachedToForeground = false;
        var attachedToTarget = false;

        try
        {
            if (foregroundThread != 0 && foregroundThread != currentThread)
            {
                attachedToForeground = AttachThreadInput (currentThread, foregroundThread, true);
            }

            if (targetThread != 0 && targetThread != currentThread && targetThread != foregroundThread)
            {
                attachedToTarget = AttachThreadInput (currentThread, targetThread, true);
            }

            _ = BringWindowToTop (hWnd);
            SetForegroundWindow (hWnd);
        }
        finally
        {
            if (attachedToTarget)
            {
                AttachThreadInput (currentThread, targetThread, false);
            }

            if (attachedToForeground)
            {
                AttachThreadInput (currentThread, foregroundThread, false);
            }
        }
    }
}
