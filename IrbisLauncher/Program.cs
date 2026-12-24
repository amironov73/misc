/*
 * Простая запускалка для АРМ Каталогизатор.
 * Занимается тем, что подсовывает Каталогизатору
 * копию INI-файла, не позволяя ему портить его.
 *
 * Рассчитана на .NET 11.0 и выше.
 */

#region Using directives

using System.Diagnostics;
using Microsoft.VisualBasic.FileIO;

#endregion

namespace IrbisLauncher;

static class Program
{
    private const string MutexName = "IrbisLauncher";

    private static void ShowMessage
        (
            string message
        )
    {
        MessageBox.Show
            (
                message,
                "ИРБИС",
                MessageBoxButtons.OK,
                MessageBoxIcon.Information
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
        // To customize application configuration such as set high DPI settings or default font,
        // see https://aka.ms/applicationconfiguration.
        ApplicationConfiguration.Initialize();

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
        if (args.Length != 4)
        {
            ShowMessage
                (
                    "Параметры запуска:\r\n\r\n"
                    + "1. Приложение\r\n"
                    + "2. INI-файл\r\n"
                    + "3. C:\\irbiswrk\\Edge\r\n"
                    + "4. Источник для Edge"
                );
            return;
        }

        try
        {
            var exeFile = args[0];
            var originalIniFile = args[1];
            var localEdge = args[2];
            var remoteEdge = args[3];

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

            if (string.IsNullOrWhiteSpace (remoteEdge))
            {
                ShowMessage ("Некорректно задано расположение удаленного Edge");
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
                    CopyWithShellUiAsync (remoteEdge, localEdge)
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
}
