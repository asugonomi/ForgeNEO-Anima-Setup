using System;
using System.Reflection;

// Run against the release binary without contacting Civitai.
class LoRARetryTests
{
    static MethodInfo retry;
    static void Check(string header, int attempt, int expected)
    {
        const string serverDate = "Sun, 06 Nov 1994 08:49:37 GMT";
        int actual = (int)retry.Invoke(null, new object[] { header, serverDate, attempt });
        if (actual != expected)
            throw new Exception(String.Format("Header {0} attempt {1}, expected {2}, got {3}",
                header, attempt, expected, actual));
    }

    static void Main(string[] args)
    {
        var catalog = Assembly.LoadFrom(args[0]).GetType("ForgeNeoLora.Catalog", true);
        retry = catalog.GetMethod("RetrySeconds", BindingFlags.NonPublic | BindingFlags.Static);
        Check(null, 0, 30);
        Check("invalid", 1, 60);
        Check("-5", 2, 120);
        Check("0", 1, 1);
        Check(" 17 ", 2, 17);
        Check("3601", 0, 3601);
        Check("9999999999999999999999", 0, int.MaxValue);
        // The server clock takes precedence even for dates in the client's past.
        Check("Sun, 06 Nov 1994 08:50:00 GMT", 0, 23);
        Check("Sun Nov  6 08:50:00 1994", 0, 23);
        Check("Sun, 06 Nov 1994 08:49:00 GMT", 0, 1);
        Console.WriteLine("10 retry delay checks passed");
    }
}
