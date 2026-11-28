using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;
using BepInEx;
using HarmonyLib;
using ORKFramework.UI;

namespace Hylics2PtBr
{
    [BepInPlugin("hylics2.ptbr", "Hylics 2 PT-BR", "1.0.0")]
    public class Plugin : BaseUnityPlugin
    {
        static readonly Dictionary<string, string> Exact = new Dictionary<string, string>();
        static readonly Dictionary<string, string> ExactUpper = new Dictionary<string, string>();
        static readonly List<KeyValuePair<Regex, string>> Patterns = new List<KeyValuePair<Regex, string>>();
        static readonly HashSet<string> Seen = new HashSet<string>();
        static StreamWriter missLog;

        void Awake()
        {
            var dir = Path.GetDirectoryName(Info.Location);
            Load(Path.Combine(dir, "ptbr.txt"));
            missLog = new StreamWriter(Path.Combine(dir, "nao_traduzidos.txt"), false, new UTF8Encoding(false)) { AutoFlush = true };
            var h = new Harmony("hylics2.ptbr");
            h.PatchAll(typeof(MultiContentPatch));
            h.PatchAll(typeof(ContentPanelPatch));
            h.PatchAll(typeof(MainMenuBoxPatch));
            h.PatchAll(typeof(ChoiceButtonPatch));
            h.PatchAll(typeof(ChoiceIconPatch));
            h.PatchAll(typeof(UGuiTextPatch));
            Logger.LogInfo($"PT-BR: {Exact.Count} exatas, {Patterns.Count} padroes");

            var texDir = Path.Combine(dir, "texturas");
            if (Directory.Exists(texDir))
                foreach (var f in Directory.GetFiles(texDir, "*.png"))
                    Textures[Path.GetFileNameWithoutExtension(f)] = File.ReadAllBytes(f);
            UnityEngine.SceneManagement.SceneManager.sceneLoaded += (s, m) => ReplaceTextures();

            var gatilho = Path.Combine(dir, "teste_auto");
            if (File.Exists(gatilho))
            {
                File.Delete(gatilho);
                StartCoroutine(AutoTest());
            }
            gatilho = Path.Combine(dir, "teste_variaveis");
            if (File.Exists(gatilho))
            {
                File.Delete(gatilho);
                StartCoroutine(AutoTestVariaveis());
            }
        }

        static readonly Dictionary<string, byte[]> Textures = new Dictionary<string, byte[]>();
        static readonly HashSet<int> Replaced = new HashSet<int>();

        static void LoadImage(UnityEngine.Texture2D tex, byte[] png)
        {
            var asm = typeof(UnityEngine.Texture2D).Assembly;
            var m = typeof(UnityEngine.Texture2D).GetMethod("LoadImage", new[] { typeof(byte[]) });
            if (m != null) { m.Invoke(tex, new object[] { png }); return; }
            var conv = asm.GetType("UnityEngine.ImageConversion");
            conv.GetMethod("LoadImage", new[] { typeof(UnityEngine.Texture2D), typeof(byte[]) })
                .Invoke(null, new object[] { tex, png });
        }

        static void TranslateStaticTexts()
        {
            foreach (var t in UnityEngine.Resources.FindObjectsOfTypeAll<UnityEngine.UI.Text>())
                if (t != null && !string.IsNullOrEmpty(t.text) && Exact.TryGetValue(t.text, out var tr))
                    t.text = tr;
        }

        void ReplaceTextures()
        {
            TranslateStaticTexts();
            if (Textures.Count == 0) return;
            foreach (var t in UnityEngine.Resources.FindObjectsOfTypeAll<UnityEngine.Texture2D>())
            {
                if (!Textures.TryGetValue(t.name, out var png) || !Replaced.Add(t.GetInstanceID())) continue;
                LoadImage(t, png);
                Logger.LogInfo("textura trocada: " + t.name);
            }
            foreach (var r in UnityEngine.Resources.FindObjectsOfTypeAll<UnityEngine.SpriteRenderer>())
            {
                var sp = r.sprite;
                if (sp == null || sp.texture == null || !Textures.ContainsKey(sp.texture.name) || sp.name.EndsWith("_ptbr")) continue;
                r.sprite = FullRect(sp);
            }
            foreach (var img in UnityEngine.Resources.FindObjectsOfTypeAll<UnityEngine.UI.Image>())
            {
                var sp = img.sprite;
                if (sp == null || sp.texture == null || !Textures.ContainsKey(sp.texture.name) || sp.name.EndsWith("_ptbr")) continue;
                img.sprite = FullRect(sp);
            }
        }

        const int DialogueBoxID = 15;
        public static bool Testing;
        public static ORKFramework.UI.MultiContent LastContent;
        public static UnityEngine.Rect LastTextBounds;

        void Update()
        {
            var ctrl = UnityEngine.Input.GetKey(UnityEngine.KeyCode.LeftControl) || UnityEngine.Input.GetKey(UnityEngine.KeyCode.RightControl);
            if (!Testing && ctrl && UnityEngine.Input.GetKeyDown(UnityEngine.KeyCode.F9))
                StartCoroutine(TestAll());
        }

        System.Collections.IEnumerator AutoTest()
        {
            yield return new UnityEngine.WaitForSeconds(20f);
            yield return StartCoroutine(TestAll());
            UnityEngine.Application.Quit();
        }

        public static string LastShown;

        System.Collections.IEnumerator AutoTestVariaveis()
        {
            yield return new UnityEngine.WaitForSeconds(20f);
            var baseDir = Path.GetDirectoryName(Info.Location);
            var dir = Path.Combine(baseDir, "teste_variaveis_saida");
            Directory.CreateDirectory(dir);
            var modelos = File.ReadAllLines(Path.Combine(baseDir, "modelos.txt"), Encoding.UTF8);
            var rel = new StreamWriter(Path.Combine(dir, "relatorio.tsv"), false, new UTF8Encoding(false));
            rel.WriteLine("idx\ttraduziu\tmodelo\tingles_resolvido\texibido");
            for (int i = 0; i < modelos.Length; i++)
            {
                var modelo = Unescape(modelos[i]);
                var resolvido = ORKFramework.TextHelper.ReplaceSpecials(modelo);
                LastShown = null;
                var box = ORKFramework.ORK.GUI.CreateInfoBox(resolvido, "", DialogueBoxID, 60f, null, null, UnityEngine.Vector2.zero);
                box.InitIn();
                for (int f = 0; f < 30 && LastShown == null; f++) yield return null;
                yield return new UnityEngine.WaitForSeconds(2.5f);
                UnityEngine.ScreenCapture.CaptureScreenshot(Path.Combine(dir, $"{i:000}.png"));
                yield return null;
                var ok = LastShown != null && LastShown != resolvido;
                rel.WriteLine($"{i}\t{(ok ? "sim" : "NAO")}\t{modelos[i]}\t{resolvido.Replace("\n", "\\n")}\t{(LastShown ?? "").Replace("\n", "\\n")}");
                box.SetOutDone();
                yield return null;
            }
            rel.Close();
            Logger.LogInfo($"teste de variaveis: {modelos.Length} frases");
            UnityEngine.Application.Quit();
        }

        System.Collections.IEnumerator TestAll()
        {
            Testing = true;
            var dir = Path.Combine(Path.GetDirectoryName(Info.Location), "teste");
            Directory.CreateDirectory(dir);
            var pares = new List<KeyValuePair<string, string>>(Exact);
            var rel = new StreamWriter(Path.Combine(dir, "relatorio.tsv"), false, new UTF8Encoding(false));
            rel.WriteLine("idx\tstatus\tlinhas_en\tlinhas_pt\tlinhas_caixa\ttexto_pt\ttexto_en");
            int ruins = 0;
            var medida = new int[2];
            for (int i = 0; i < pares.Count; i++)
            {
                float alturaCaixa = 0, alturaLinha = 1;
                for (int k = 0; k < 2; k++)
                {
                    var texto = k == 0 ? pares[i].Key : pares[i].Value;
                    LastContent = null;
                    var box = ORKFramework.ORK.GUI.CreateInfoBox(texto, "", DialogueBoxID, 60f, null, null, UnityEngine.Vector2.zero);
                    box.InitIn();
                    for (int f = 0; f < 30 && LastContent == null; f++) yield return null;
                    var ys = new HashSet<int>();
                    if (LastContent != null)
                        foreach (var l in LastContent.label)
                        {
                            ys.Add((int)l.bounds.y);
                            alturaLinha = Math.Max(alturaLinha, l.bounds.height);
                        }
                    medida[k] = ys.Count;
                    alturaCaixa = LastTextBounds.height;
                    if (k == 1 && medida[1] > medida[0] && medida[1] * alturaLinha > alturaCaixa + 1)
                    {
                        ruins++;
                        yield return new UnityEngine.WaitForSeconds(0.4f);
                        UnityEngine.ScreenCapture.CaptureScreenshot(Path.Combine(dir, $"{i:0000}.png"));
                        yield return null;
                    }
                    box.SetOutDone();
                    yield return null;
                }
                var cabe = (int)(alturaCaixa / alturaLinha);
                var status = medida[1] > medida[0] && medida[1] > cabe ? "ESTOUROU" : medida[1] > medida[0] ? "linha_a_mais" : "ok";
                rel.WriteLine($"{i}\t{status}\t{medida[0]}\t{medida[1]}\t{cabe}\t{pares[i].Value.Replace("\n", "\\n")}\t{pares[i].Key.Replace("\n", "\\n")}");
            }
            rel.Close();
            Logger.LogInfo($"teste de layout: {pares.Count} textos, {ruins} com problema");
            Testing = false;
        }

        static readonly Dictionary<int, UnityEngine.Sprite> FullRects = new Dictionary<int, UnityEngine.Sprite>();

        static UnityEngine.Sprite FullRect(UnityEngine.Sprite sp)
        {
            if (FullRects.TryGetValue(sp.GetInstanceID(), out var cached)) return cached;
            var rect = sp.rect;
            var pivot = new UnityEngine.Vector2(sp.pivot.x / rect.width, sp.pivot.y / rect.height);
            var n = UnityEngine.Sprite.Create(sp.texture, rect, pivot, sp.pixelsPerUnit, 0, UnityEngine.SpriteMeshType.FullRect);
            n.name = sp.name + "_ptbr";
            FullRects[sp.GetInstanceID()] = n;
            return n;
        }

        static void Load(string path)
        {
            foreach (var raw in File.ReadAllLines(path, Encoding.UTF8))
            {
                var tab = raw.IndexOf('\t');
                if (tab <= 0) continue;
                var k = raw.Substring(0, tab);
                var v = Unescape(raw.Substring(tab + 1));
                if (k.StartsWith("r:"))
                    Patterns.Add(new KeyValuePair<Regex, string>(new Regex(k.Substring(2), RegexOptions.Singleline), v));
                else
                    Exact[Unescape(k)] = v;
            }
            foreach (var kv in Exact)
            {
                var up = kv.Key.ToUpperInvariant();
                if (!ExactUpper.ContainsKey(up)) ExactUpper[up] = kv.Value;
            }
        }

        static string Unescape(string s) => s.Replace("\\n", "\n").Replace("\\t", "\t");

        public static string Translate(string text)
        {
            if (string.IsNullOrEmpty(text)) return text;
            if (Exact.TryGetValue(text, out var t)) return t;
            if (text.ToUpperInvariant() == text && ExactUpper.TryGetValue(text, out t)) return t.ToUpperInvariant();
            foreach (var p in Patterns)
            {
                var m = p.Key.Match(text);
                if (!m.Success) continue;
                var res = p.Value;
                for (int i = m.Groups.Count - 1; i >= 1; i--)
                {
                    var g = m.Groups[i].Value;
                    res = res.Replace("$" + i, Exact.TryGetValue(g, out var gt) ? gt : g);
                }
                return res;
            }
            if (Seen.Add(text)) missLog?.WriteLine(text.Replace("\n", "\\n"));
            return text;
        }

    }

    [HarmonyPatch(typeof(ORKFramework.UIHelper), "CreateContentPanel")]
    static class ContentPanelPatch
    {
        static void Postfix(UnityEngine.GameObject __result)
        {
            var rt = __result?.GetComponent<UnityEngine.RectTransform>();
            if (rt != null) rt.sizeDelta = new UnityEngine.Vector2(rt.sizeDelta.x * 2f, rt.sizeDelta.y);
        }
    }

    [HarmonyPatch(typeof(ORKFramework.GUIBoxesSettings), "Create", typeof(int))]
    static class MainMenuBoxPatch
    {
        const float ShiftLeft = 70f;

        static void Postfix(int index, ORKFramework.GUIBox __result)
        {
            if (__result == null || index != ORKFramework.ORK.MainMenu.menu.guiBoxID) return;
            __result.bounds.x -= ShiftLeft;
        }
    }

    [HarmonyPatch(typeof(ORKFramework.ChoiceContent), "InitContent")]
    static class ChoiceButtonPatch
    {
        static void Postfix(ORKFramework.ChoiceContent __instance, ORKFramework.ButtonSettings settings)
        {
            var labels = __instance.contentLabel?.label;
            if (labels == null) return;
            float right = 0f;
            foreach (var l in labels) right = Math.Max(right, l.bounds.x + l.bounds.width);
            TextRight[Key(__instance.buttonBounds)] = right;
            right += settings.padding.z;
            if (right > __instance.buttonBounds.width) __instance.buttonBounds.width = right;
        }

        public static readonly Dictionary<long, float> TextRight = new Dictionary<long, float>();
        public static long Key(UnityEngine.Rect r) => ((long)Math.Round(r.x) << 32) ^ (long)Math.Round(r.y);
    }

    [HarmonyPatch(typeof(ORKFramework.ChoiceIconSettings), "SetObjectPosition")]
    static class ChoiceIconPatch
    {
        const float Gap = 30f;

        static void Postfix(UnityEngine.RectTransform iconObject, UnityEngine.Rect buttonBounds, UnityEngine.Rect contentBounds)
        {
            if (iconObject == null || !ChoiceButtonPatch.TextRight.TryGetValue(ChoiceButtonPatch.Key(buttonBounds), out var right)) return;
            var minX = contentBounds.x + buttonBounds.x + right + Gap;
            var p = iconObject.anchoredPosition;
            if (p.x < minX) iconObject.anchoredPosition = new UnityEngine.Vector2(minX, p.y);
        }
    }

    [HarmonyPatch(typeof(UnityEngine.UI.Text), "text", MethodType.Setter)]
    static class UGuiTextPatch
    {
        static readonly Dictionary<int, bool> NoMapper = new Dictionary<int, bool>();

        static bool InControlMapper(UnityEngine.UI.Text t)
        {
            var id = t.GetInstanceID();
            if (NoMapper.TryGetValue(id, out var r)) return r;
            r = false;
            for (var tr = t.transform; tr != null && !r; tr = tr.parent)
                foreach (var c in tr.GetComponents<UnityEngine.MonoBehaviour>())
                    if (c != null && c.GetType().FullName == "Rewired.UI.ControlMapper.ControlMapper") { r = true; break; }
            NoMapper[id] = r;
            return r;
        }

        static void Prefix(UnityEngine.UI.Text __instance, ref string value)
        {
            if (string.IsNullOrEmpty(value) || !InControlMapper(__instance)) return;
            value = Plugin.Translate(value);
        }
    }

    [HarmonyPatch]
    static class MultiContentPatch
    {
        static System.Reflection.MethodBase TargetMethod()
        {
            foreach (var c in typeof(MultiContent).GetConstructors())
                if (c.GetParameters().Length == 13) return c;
            throw new Exception("construtor MultiContent nao encontrado");
        }

        static void Prefix(ref string text, ref UnityEngine.Rect textBounds)
        {
            if (Plugin.Testing) return;
            var orig = text;
            text = Plugin.Translate(text);
            if (orig != null && orig.Trim().Length > 0) Plugin.LastShown = text;
            if (orig == null || ReferenceEquals(orig, text) || orig.Length > 24 || orig.IndexOf('\n') >= 0) return;
            if (text.Length > orig.Length)
                textBounds.width *= Math.Min(3f, (float)text.Length / orig.Length);
        }

        static void Postfix(MultiContent __instance, string text, UnityEngine.Rect textBounds)
        {
            if (!Plugin.Testing || string.IsNullOrEmpty(text) || text.Trim().Length == 0) return;
            Plugin.LastContent = __instance;
            Plugin.LastTextBounds = textBounds;
        }
    }
}
