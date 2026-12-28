plugins { java }

val testSourceSet = sourceSets.named("test")
val selfTest by tasks.registering(JavaExec::class) {
    dependsOn(tasks.named("testClasses"))
    classpath = testSourceSet.get().runtimeClasspath
    mainClass.set("net.practicenetwork.core.ContainerBudgetTest")
}
tasks.test { enabled = false }
tasks.check { dependsOn(selfTest) }
