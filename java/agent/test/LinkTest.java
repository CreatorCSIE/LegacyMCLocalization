import java.io.File;
import java.net.URL;
import java.net.URLClassLoader;

/** 强制链接（验证）织入后的 sj：-javaagent + boot/a 下 Class.forName("sj",true)。 */
public class LinkTest {
    public static void main(String[] a) throws Exception {
        URL[] urls = { new File(a[0]).toURI().toURL() };
        URLClassLoader cl = new URLClassLoader(urls, LinkTest.class.getClassLoader());
        try {
            Class<?> c = Class.forName("sj", true, cl);
            System.out.println("LINK-OK " + c);
        } catch (Throwable t) {
            System.out.println("LINK-FAIL " + t);
            t.printStackTrace(System.out);
        }
    }
}
