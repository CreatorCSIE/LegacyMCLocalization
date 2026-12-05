package probe.injected;

/**
 * Phase 0 案卷⑥ 探针件：打进 res-inject.jar，验证 appendToSystemClassLoaderSearch
 * 后注入 jar 里的**类**（模拟词典类消费场景）能否被游戏侧 Class.forName 命中。
 */
public final class InjectedDict {

    public static final String MARKER = "PROBE-INJECTED-DICT-v1";

    private InjectedDict() {
    }
}
