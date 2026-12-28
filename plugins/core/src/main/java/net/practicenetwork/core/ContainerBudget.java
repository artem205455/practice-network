package net.practicenetwork.core;

/** Container and JVM heap limits, expressed in MiB. */
public record ContainerBudget(int containerMiB, int initialHeapMiB, int maxHeapMiB) {
    public ContainerBudget {
        if (containerMiB <= 0 || initialHeapMiB <= 0 || maxHeapMiB < initialHeapMiB
                || maxHeapMiB >= containerMiB) {
            throw new IllegalArgumentException("Invalid heap/container budget");
        }
    }

    public int nonHeapHeadroomMiB() { return containerMiB - maxHeapMiB; }
}
