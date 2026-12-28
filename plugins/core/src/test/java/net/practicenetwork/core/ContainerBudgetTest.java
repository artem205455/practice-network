package net.practicenetwork.core;

public final class ContainerBudgetTest {
    public static void main(String[] args) {
        var backend = new ContainerBudget(16384, 4096, 14336);
        var proxy = new ContainerBudget(4096, 1024, 3072);
        if (backend.nonHeapHeadroomMiB() != 2048 || proxy.nonHeapHeadroomMiB() != 1024) {
            throw new AssertionError("Unexpected headroom");
        }
        reject(1024, 512, 1024);
        reject(1024, 900, 512);
        reject(0, 0, 0);
        System.out.println("Container budget checks passed.");
    }
    private static void reject(int container, int initial, int max) {
        try {
            new ContainerBudget(container, initial, max);
            throw new AssertionError("Invalid budget accepted");
        } catch (IllegalArgumentException expected) { }
    }
}
