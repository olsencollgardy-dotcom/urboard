using System;
using System.IO;
using System.Diagnostics;
using System.Threading;
static class NowShortcut {
    static int Main(string[] args) {
        string local = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
        string app = Path.Combine(local,"Programs","urboard","UrBoard.exe");
        if (!File.Exists(app)) return 1;
        string folder = Path.Combine(local,"UrBoardNow","requests");
        Directory.CreateDirectory(folder);
        string path = Path.Combine(folder,DateTimeOffset.UtcNow.ToUnixTimeMilliseconds()+".now");
        try {
            using (new FileStream(path,FileMode.CreateNew,FileAccess.Write,FileShare.Read)) {}
        } catch (IOException) { return 2; }
        try {
            if(args.Length==1 && args[0]=="--self-test")return File.Exists(path)?0:3;
            Process.Start(new ProcessStartInfo(app){UseShellExecute=true,WorkingDirectory=Path.GetDirectoryName(app)});
            Thread.Sleep(30000);
        } finally {File.Delete(path);}
        return 0;
    }
}
