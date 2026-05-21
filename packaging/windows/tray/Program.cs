using System.Diagnostics;
using System.Drawing.Drawing2D;
using System.Runtime.InteropServices;
using Microsoft.Win32;

namespace BizSuite.Tray;

internal static class Program
{
    [STAThread]
    private static void Main()
    {
        ApplicationConfiguration.Initialize();
        Application.Run(new TrayContext());
    }
}

internal sealed class TrayContext : ApplicationContext
{
    private const string ServiceName = "BizSuiteService";
    private const string RunKey = @"Software\Microsoft\Windows\CurrentVersion\Run";
    private const string RunValue = "BizSuiteTray";

    private readonly HttpClient httpClient = new() { Timeout = TimeSpan.FromSeconds(2) };
    private readonly NotifyIcon notifyIcon;
    private readonly System.Windows.Forms.Timer refreshTimer;
    private readonly Icon runningIcon;
    private readonly Icon stoppedIcon;
    private readonly string installDir;
    private readonly string dataDir;
    private readonly string port;
    private bool backendHealthy;
    private bool serviceRunning;
    private bool refreshInProgress;

    public TrayContext()
    {
        installDir = ReadLocalMachineValue("InstallDir") ?? AppContext.BaseDirectory;
        dataDir = ReadLocalMachineValue("DataDir") ?? Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.CommonApplicationData),
            "BizSuite"
        );
        port = ReadLocalMachineValue("Port") ?? "8000";
        runningIcon = CreateTrayIcon(TrayIconState.Running);
        stoppedIcon = CreateTrayIcon(TrayIconState.Stopped);

        notifyIcon = new NotifyIcon
        {
            Icon = stoppedIcon,
            Text = "BizSuite - \u5df2\u505c\u6b62",
            Visible = true,
        };
        notifyIcon.DoubleClick += (_, _) => OpenApp();

        refreshTimer = new System.Windows.Forms.Timer { Interval = 5000 };
        refreshTimer.Tick += async (_, _) => await RefreshStatusAsync();
        refreshTimer.Start();

        BuildMenu();
        _ = RefreshStatusAsync();
    }

    private string AppUrl => $"http://127.0.0.1:{port}/";
    private string HealthUrl => $"{AppUrl}api/health/";

    private void BuildMenu()
    {
        notifyIcon.Icon = backendHealthy ? runningIcon : stoppedIcon;
        notifyIcon.Text = backendHealthy
            ? "BizSuite - \u8fd0\u884c\u4e2d"
            : serviceRunning
                ? "BizSuite - \u542f\u52a8\u4e2d\u6216\u5f02\u5e38"
                : "BizSuite - \u5df2\u505c\u6b62";

        var menu = new ContextMenuStrip();
        menu.Items.Add("\u6253\u5f00\u4e1a\u52a1\u7cfb\u7edf", null, (_, _) => OpenApp());
        menu.Items.Add(
            $"\u8bbf\u95ee\u5730\u5740\uff1a{AppUrl}",
            null,
            (_, _) => Clipboard.SetText(AppUrl)
        );
        menu.Items.Add(new ToolStripSeparator());
        menu.Items.Add(
            $"\u670d\u52a1\u72b6\u6001\uff1a{(serviceRunning ? "\u8fd0\u884c\u4e2d" : "\u5df2\u505c\u6b62")}"
        ).Enabled = false;
        menu.Items.Add(
            $"\u540e\u7aef\u72b6\u6001\uff1a{BackendStatusText()}"
        ).Enabled = false;
        menu.Items.Add("\u542f\u52a8\u670d\u52a1", null, (_, _) => RunSc("start"));
        menu.Items.Add("\u505c\u6b62\u670d\u52a1", null, (_, _) => RunSc("stop"));
        menu.Items.Add("\u91cd\u542f\u670d\u52a1", null, (_, _) =>
        {
            RunSc("stop");
            Thread.Sleep(1500);
            RunSc("start");
        });
        menu.Items.Add(new ToolStripSeparator());
        menu.Items.Add("\u7acb\u5373\u5907\u4efd", null, (_, _) => RunBackup());
        menu.Items.Add("\u6253\u5f00\u6570\u636e\u76ee\u5f55", null, (_, _) => OpenPath(dataDir));
        menu.Items.Add(
            "\u6253\u5f00\u5907\u4efd\u76ee\u5f55",
            null,
            (_, _) => OpenPath(Path.Combine(dataDir, "backups"))
        );
        menu.Items.Add(
            "\u67e5\u770b\u65e5\u5fd7",
            null,
            (_, _) => OpenPath(Path.Combine(dataDir, "logs"))
        );
        menu.Items.Add(new ToolStripSeparator());
        menu.Items.Add(
            $"\u5f00\u673a\u81ea\u542f\uff1a{(IsAutoStartEnabled() ? "\u5df2\u542f\u7528" : "\u5df2\u7981\u7528")}",
            null,
            (_, _) => ToggleAutoStart()
        );
        menu.Items.Add("\u9000\u51fa\u5e94\u7528", null, (_, _) => ExitApp());

        var oldMenu = notifyIcon.ContextMenuStrip;
        notifyIcon.ContextMenuStrip = menu;
        oldMenu?.Dispose();
    }

    private string BackendStatusText()
    {
        if (backendHealthy)
        {
            return "\u5df2\u542f\u52a8";
        }

        return serviceRunning ? "\u542f\u52a8\u4e2d\u6216\u5f02\u5e38" : "\u5df2\u505c\u6b62";
    }

    private static string? ReadLocalMachineValue(string name)
    {
        using var key = Registry.LocalMachine.OpenSubKey(@"Software\BizSuite");
        return key?.GetValue(name)?.ToString();
    }

    private enum TrayIconState
    {
        Running,
        Stopped,
    }

    private static Icon CreateTrayIcon(TrayIconState state)
    {
        using var bitmap = new Bitmap(64, 64);
        using var graphics = Graphics.FromImage(bitmap);
        graphics.SmoothingMode = SmoothingMode.AntiAlias;
        graphics.Clear(Color.Transparent);

        var backgroundColor = state == TrayIconState.Running
            ? Color.FromArgb(0x1f, 0x4e, 0x79)
            : Color.FromArgb(0x78, 0x80, 0x8a);
        var accentColor = state == TrayIconState.Running
            ? Color.FromArgb(0x8f, 0xd3, 0xff)
            : Color.FromArgb(0xd1, 0xd5, 0xdb);

        using var background = new SolidBrush(backgroundColor);
        using var white = new SolidBrush(Color.White);
        using var accent = new SolidBrush(accentColor);

        using var roundedRect = RoundedRectangle(new Rectangle(0, 0, 64, 64), 12);
        graphics.FillPath(background, roundedRect);
        graphics.FillRectangle(white, 16, 14, 32, 9);
        graphics.FillRectangle(white, 16, 28, 32, 6);
        graphics.FillRectangle(white, 16, 39, 20, 6);
        graphics.FillRectangle(accent, 41, 38, 7, 12);
        graphics.FillRectangle(accent, 30, 45, 7, 5);

        var handle = bitmap.GetHicon();
        try
        {
            return (Icon)Icon.FromHandle(handle).Clone();
        }
        finally
        {
            DestroyIcon(handle);
        }
    }

    private static GraphicsPath RoundedRectangle(Rectangle bounds, int radius)
    {
        var path = new GraphicsPath();
        var diameter = radius * 2;
        path.AddArc(bounds.Left, bounds.Top, diameter, diameter, 180, 90);
        path.AddArc(bounds.Right - diameter, bounds.Top, diameter, diameter, 270, 90);
        path.AddArc(bounds.Right - diameter, bounds.Bottom - diameter, diameter, diameter, 0, 90);
        path.AddArc(bounds.Left, bounds.Bottom - diameter, diameter, diameter, 90, 90);
        path.CloseFigure();
        return path;
    }

    [DllImport("user32.dll", SetLastError = true)]
    private static extern bool DestroyIcon(IntPtr handle);

    private async Task RefreshStatusAsync()
    {
        if (refreshInProgress)
        {
            return;
        }

        refreshInProgress = true;
        try
        {
            serviceRunning = await Task.Run(IsServiceRunning);
            backendHealthy = serviceRunning && await IsBackendHealthyAsync();
            BuildMenu();
        }
        finally
        {
            refreshInProgress = false;
        }
    }

    private async Task<bool> IsBackendHealthyAsync()
    {
        try
        {
            using var response = await httpClient.GetAsync(HealthUrl);
            return response.IsSuccessStatusCode;
        }
        catch
        {
            return false;
        }
    }

    private bool IsServiceRunning()
    {
        try
        {
            var output = RunProcess("sc.exe", $"query {ServiceName}", false);
            return output.Contains("RUNNING", StringComparison.OrdinalIgnoreCase);
        }
        catch
        {
            return false;
        }
    }

    private void RunSc(string action)
    {
        try
        {
            try
            {
                RunProcess("sc.exe", $"{action} {ServiceName}", true);
            }
            catch
            {
                RunProcessElevated("sc.exe", $"{action} {ServiceName}");
            }

            Thread.Sleep(1000);
            _ = RefreshStatusAsync();
        }
        catch (Exception ex)
        {
            MessageBox.Show(ex.Message, "BizSuite", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }

    private void RunBackup()
    {
        var script = Path.Combine(installDir, "scripts", "backup-now.cmd");
        if (!File.Exists(script))
        {
            MessageBox.Show(
                "\u672a\u627e\u5230\u5907\u4efd\u811a\u672c\u3002",
                "BizSuite",
                MessageBoxButtons.OK,
                MessageBoxIcon.Error
            );
            return;
        }

        try
        {
            RunProcess(script, "", true);
            MessageBox.Show(
                "\u5907\u4efd\u5df2\u5b8c\u6210\u3002",
                "BizSuite",
                MessageBoxButtons.OK,
                MessageBoxIcon.Information
            );
        }
        catch (Exception ex)
        {
            MessageBox.Show(ex.Message, "BizSuite", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }

    private void ExitApp()
    {
        var result = MessageBox.Show(
            "\u9000\u51fa\u540e\u5c06\u505c\u6b62 BizSuite \u670d\u52a1\uff0c\u5f53\u524d\u6253\u5f00\u7684\u4e1a\u52a1\u9875\u9762\u5c06\u65e0\u6cd5\u7ee7\u7eed\u4f7f\u7528\u3002\n\n\u662f\u5426\u9000\u51fa\uff1f",
            "\u9000\u51fa BizSuite",
            MessageBoxButtons.OKCancel,
            MessageBoxIcon.Warning
        );
        if (result != DialogResult.OK)
        {
            return;
        }

        RunSc("stop");
        notifyIcon.Visible = false;
        notifyIcon.Dispose();
        refreshTimer.Dispose();
        runningIcon.Dispose();
        stoppedIcon.Dispose();
        httpClient.Dispose();
        Application.Exit();
    }

    private void OpenApp()
    {
        OpenPath(AppUrl);
    }

    private static void OpenPath(string path)
    {
        try
        {
            if (!Uri.TryCreate(path, UriKind.Absolute, out var uri) || uri.Scheme == "file")
            {
                Directory.CreateDirectory(path);
            }

            Process.Start(new ProcessStartInfo(path) { UseShellExecute = true });
        }
        catch
        {
            Process.Start(new ProcessStartInfo("explorer.exe", path) { UseShellExecute = true });
        }
    }

    private bool IsAutoStartEnabled()
    {
        using var key = Registry.CurrentUser.OpenSubKey(RunKey);
        return key?.GetValue(RunValue)?.ToString()?.Contains("BizSuiteTray.exe") == true;
    }

    private void ToggleAutoStart()
    {
        using var key = Registry.CurrentUser.OpenSubKey(RunKey, writable: true)
            ?? Registry.CurrentUser.CreateSubKey(RunKey);

        if (IsAutoStartEnabled())
        {
            key.DeleteValue(RunValue, false);
        }
        else
        {
            key.SetValue(
                RunValue,
                $"\"{Path.Combine(installDir, "tray", "BizSuiteTray.exe")}\""
            );
        }

        BuildMenu();
    }

    private static string RunProcess(string fileName, string arguments, bool throwOnError)
    {
        var info = new ProcessStartInfo(fileName, arguments)
        {
            CreateNoWindow = true,
            RedirectStandardError = true,
            RedirectStandardOutput = true,
            UseShellExecute = false,
        };

        using var process = Process.Start(info)
            ?? throw new InvalidOperationException(
                "\u65e0\u6cd5\u542f\u52a8\u8fdb\u7a0b\u3002"
            );
        process.WaitForExit();

        var output = process.StandardOutput.ReadToEnd() + process.StandardError.ReadToEnd();
        if (throwOnError && process.ExitCode != 0)
        {
            throw new InvalidOperationException(output.Trim());
        }

        return output;
    }

    private static void RunProcessElevated(string fileName, string arguments)
    {
        using var process = Process.Start(new ProcessStartInfo(fileName, arguments)
        {
            UseShellExecute = true,
            Verb = "runas",
        });

        if (process == null)
        {
            throw new InvalidOperationException(
                "\u65e0\u6cd5\u4ee5\u7ba1\u7406\u5458\u6743\u9650\u542f\u52a8\u8fdb\u7a0b\u3002"
            );
        }

        process.WaitForExit();
        if (process.ExitCode != 0)
        {
            throw new InvalidOperationException(
                "\u670d\u52a1\u63a7\u5236\u547d\u4ee4\u672a\u6210\u529f\u5b8c\u6210\u3002"
            );
        }
    }
}
