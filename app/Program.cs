using System;
using System.Drawing;
using System.IO;
using System.Reflection;
using System.Text;
using System.Threading.Tasks;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

namespace IcoGen
{
    internal static class Program
    {
        internal static string LogPath;

        internal static void Log(string msg)
        {
            if (LogPath == null) return;
            try
            {
                File.AppendAllText(LogPath, DateTime.Now.ToString("HH:mm:ss.fff") + " " + msg + "\r\n");
            }
            catch { }
        }

        [STAThread]
        private static int Main(string[] args)
        {
            ApplicationConfiguration.Initialize();

            // 隐藏的自检参数：--selftest <输出目录>，用于自动化验证打包后的程序
            string selfTestDir = null;
            for (int i = 0; i < args.Length - 1; i++)
            {
                if (args[i] == "--selftest") selfTestDir = args[i + 1];
            }
            if (selfTestDir != null)
            {
                Directory.CreateDirectory(selfTestDir);
                LogPath = Path.Combine(selfTestDir, "selftest.log");
                Log("selftest start");
            }

            using (var form = new MainForm(selfTestDir))
            {
                Application.Run(form);
                Log("exit code = " + form.ExitCode);
                return form.ExitCode;
            }
        }
    }

    internal sealed class MainForm : Form
    {
        private readonly WebView2 _web;
        private readonly string _selfTestDir;
        private Timer _timeout;
        public int ExitCode { get; private set; }

        public MainForm(string selfTestDir)
        {
            _selfTestDir = selfTestDir;

            Text = "ICO 生成器";
            StartPosition = FormStartPosition.CenterScreen;
            ClientSize = new Size(1200, 880);
            MinimumSize = new Size(980, 700);
            BackColor = Color.FromArgb(244, 245, 249);
            AutoScaleMode = AutoScaleMode.Dpi;

            try
            {
                using (var s = Assembly.GetExecutingAssembly().GetManifestResourceStream("app.ico"))
                {
                    if (s != null) Icon = new Icon(s);
                }
            }
            catch { }

            _web = new WebView2
            {
                Dock = DockStyle.Fill,
                DefaultBackgroundColor = Color.FromArgb(244, 245, 249)
            };
            Controls.Add(_web);

            Load += async (s, e) => await InitAsync();
        }

        private static string LoadHtml()
        {
            using (var s = Assembly.GetExecutingAssembly().GetManifestResourceStream("ico-generator.html"))
            using (var r = new StreamReader(s, Encoding.UTF8))
            {
                return r.ReadToEnd();
            }
        }

        private async Task InitAsync()
        {
            try
            {
                Program.Log("init: creating environment");
                string udf = Path.Combine(
                    Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                    "IcoGenerator", "WebView2");
                var options = new CoreWebView2EnvironmentOptions("--no-sandbox --disable-gpu");
                var env = await CoreWebView2Environment.CreateAsync(null, udf, options);
                Program.Log("init: environment ok, ensuring core");
                await _web.EnsureCoreWebView2Async(env);
                Program.Log("init: core ready");
            }
            catch (Exception ex)
            {
                Program.Log("init failed: " + ex);
                if (_selfTestDir != null)
                {
                    ExitCode = 3;
                    Close();
                    return;
                }
                MessageBox.Show(this,
                    "无法启动内置的页面内核（WebView2）。\n请先安装 Microsoft Edge WebView2 Runtime 再打开本程序。\n\n" + ex.Message,
                    "ICO 生成器", MessageBoxButtons.OK, MessageBoxIcon.Error);
                ExitCode = 3;
                Close();
                return;
            }

            var core = _web.CoreWebView2;
            core.Settings.AreDevToolsEnabled = false;
            core.Settings.AreDefaultContextMenusEnabled = false;
            core.Settings.IsStatusBarEnabled = false;
            core.Settings.IsZoomControlEnabled = false;
            try { _web.AllowExternalDrop = true; } catch { }

            core.DownloadStarting += OnDownloadStarting;
            core.NavigationCompleted += OnNavigationCompleted;
            core.ProcessFailed += (s, e) => Program.Log("ProcessFailed: " + e.ProcessFailedKind);

            string html = LoadHtml();
            Program.Log("init: NavigateToString len=" + html.Length);
            core.NavigateToString(html);
        }

        private void OnNavigationCompleted(object sender, CoreWebView2NavigationCompletedEventArgs e)
        {
            Program.Log("NavigationCompleted success=" + e.IsSuccess + " status=" + e.WebErrorStatus);
            if (!e.IsSuccess) return;
            if (_selfTestDir != null) _ = RunSelfTestAsync();
        }

        private void OnDownloadStarting(object sender, CoreWebView2DownloadStartingEventArgs e)
        {
            string suggested = Path.GetFileName(e.ResultFilePath);
            if (string.IsNullOrEmpty(suggested)) suggested = "icon.ico";
            Program.Log("DownloadStarting suggested=" + suggested);

            // 自检模式：直接写到指定目录，不弹保存框
            if (_selfTestDir != null)
            {
                string target = Path.GetFullPath(Path.Combine(_selfTestDir, suggested));
                e.ResultFilePath = target;
                e.Handled = true;
                Program.Log("selftest download target=" + target);
                var op = e.DownloadOperation;
                op.StateChanged += (s, a) =>
                {
                    Program.Log("Download state=" + op.State + " kind=" + op.InterruptReason + " result=" + op.ResultFilePath);
                    if (op.State == CoreWebView2DownloadState.Completed) FinishSelfTest();
                    else if (op.State == CoreWebView2DownloadState.Interrupted) { ExitCode = 4; Close(); }
                };
                return;
            }

            // 正常模式：弹出“另存为”对话框
            using (var dlg = new SaveFileDialog())
            {
                dlg.Title = "保存 ICO 文件";
                dlg.Filter = "ICO 图标文件 (*.ico)|*.ico";
                dlg.FileName = suggested;
                dlg.DefaultExt = "ico";
                dlg.AddExtension = true;
                dlg.OverwritePrompt = true;
                string downloads = Path.Combine(
                    Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), "Downloads");
                if (Directory.Exists(downloads)) dlg.InitialDirectory = downloads;

                if (dlg.ShowDialog(this) != DialogResult.OK)
                {
                    e.Cancel = true;
                    e.Handled = true;
                    return;
                }

                e.ResultFilePath = dlg.FileName;
                e.Handled = true;
                var op = e.DownloadOperation;
                op.StateChanged += (s, a) =>
                {
                    if (op.State == CoreWebView2DownloadState.Interrupted)
                    {
                        MessageBox.Show(this, "文件保存失败，请重试。", "ICO 生成器",
                            MessageBoxButtons.OK, MessageBoxIcon.Warning);
                    }
                };
            }
        }

        /* ---------- 自检：拖入一张生成的 PNG → 等打包完成 → 触发下载 → 校验文件头 ---------- */

        private async Task RunSelfTestAsync()
        {
            Program.Log("selftest: script start");
            _timeout = new Timer { Interval = 25000 };
            _timeout.Tick += (s, e) => { _timeout.Stop(); Program.Log("selftest: timeout"); ExitCode = 5; Close(); };
            _timeout.Start();

            const string js = @"
(async () => {
  const c = document.createElement('canvas');
  c.width = 1024; c.height = 1024;
  const g = c.getContext('2d');
  const grd = g.createLinearGradient(0, 0, 0, 1024);
  grd.addColorStop(0, '#6366f1');
  grd.addColorStop(1, '#0ea5e9');
  g.fillStyle = grd;
  g.fillRect(0, 0, 1024, 1024);
  const blob = await new Promise(r => c.toBlob(r, 'image/png'));
  const dt = new DataTransfer();
  dt.items.add(new File([blob], 'selftest.png', { type: 'image/png' }));
  document.body.dispatchEvent(new DragEvent('drop', { dataTransfer: dt, bubbles: true, cancelable: true }));
  const t0 = Date.now();
  while (Date.now() - t0 < 10000) {
    if (document.getElementById('summary').textContent.startsWith('已打包 7 个尺寸')) break;
    await new Promise(r => setTimeout(r, 100));
  }
  const s = document.getElementById('summary').textContent;
  document.getElementById('downloadBtn').click();
  return s;
})()";

            try
            {
                string res = await _web.CoreWebView2.ExecuteScriptAsync(js);
                Program.Log("selftest: script returned " + res);
            }
            catch (Exception ex)
            {
                Program.Log("selftest: script error " + ex);
                ExitCode = 6;
                Close();
            }
        }

        private void FinishSelfTest()
        {
            try
            {
                if (_timeout != null) _timeout.Stop();
                bool ok = false;
                foreach (string f in Directory.GetFiles(_selfTestDir, "*.ico"))
                {
                    byte[] b = File.ReadAllBytes(f);
                    Program.Log("selftest: file " + Path.GetFileName(f) + " len=" + b.Length +
                                " head=" + BitConverter.ToString(b, 0, Math.Min(6, b.Length)));
                    // ICONDIR: reserved=0, type=1, count=7
                    if (b.Length > 1000 &&
                        b[0] == 0 && b[1] == 0 && b[2] == 1 && b[3] == 0 && b[4] == 7 && b[5] == 0)
                    {
                        ok = true;
                    }
                }
                ExitCode = ok ? 0 : 8;
            }
            catch (Exception ex)
            {
                Program.Log("selftest: finish error " + ex);
                ExitCode = 9;
            }
            Close();
        }
    }
}
