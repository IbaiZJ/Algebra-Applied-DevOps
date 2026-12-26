# Lab 6 report: build automation and Docker image builds

The two sample applications and all their Dockerfiles are in [docker-build-demo](https://github.com/IbaiZJ/docker-build-demo). The Docker build of the hospital project is described in [docker-build.md](docker-build.md).

## Task 1: Native builds

The .NET SDK and the JDK are not installed on my computer, so I ran the native build commands inside containers of `mcr.microsoft.com/dotnet/sdk:10.0` and `maven:3-eclipse-temurin-21`, with the project folder mounted. Both applications were also started there and answered on port 8080: the .NET one with the `/weatherforecast` JSON, and the Java one with a 404 page, because it has no routes yet.

### Build steps

| Step | .NET | Java (Maven) |
|------|------|--------------|
| Download dependencies | `dotnet restore` | Done automatically by the first phase that needs them |
| Compile | `dotnet build --configuration Release --no-restore` | `mvn compile` |
| Test | `dotnet test --configuration Release --no-build` | `mvn test` |
| Package | `dotnet publish src/DemoApi -c Release -o publish --no-build` | `mvn package` |
| Result | `publish/` folder, 924 KB | `target/demo-0.0.1-SNAPSHOT.jar`, 20.3 MB |

In .NET each step is a separate command, and `--no-restore` and `--no-build` avoid repeating the previous one. In Maven, asking for a phase also runs all the earlier ones, so `mvn verify` compiles, tests and packages.

The sizes are not directly comparable: the Spring Boot `.jar` includes the web server and all the libraries, while the `publish/` folder needs the ASP.NET runtime to be installed.

### Debug and Release

| | Debug | Release |
|---|---|---|
| `DemoApi.dll` | 29,696 bytes | 28,672 bytes |
| `DemoApi.pdb` | 34,008 bytes | 32,304 bytes |

Release turns on the compiler optimizations, so its code is smaller and faster. Debug keeps the code close to the source, which makes it easier to follow step by step. The difference is small here because the application has very little code. Both create a `.pdb` file, which links the compiled code to the source lines. The version that is delivered is always Release.

### Contents of `pom.xml`

- **`<parent>`:** `spring-boot-starter-parent` 4.2.1. It sets the versions of the dependencies and plugins, so they do not have to be written one by one.
- **`<properties>`:** `java.version` is 21, the Java version used to compile.
- **`<dependencies>`:** `spring-boot-starter-webmvc` for the web application, and `spring-boot-starter-webmvc-test` only for the tests.
- **`<build><plugins>`:** `spring-boot-maven-plugin` creates a `.jar` that can be run directly with `java -jar`.

## Task 2: Anatomy of a Dockerfile

**1. Which instructions create layers with files, and which only change metadata?**
`COPY` and `RUN` create layers with files, on top of the layers of the base image in `FROM`. `ENV`, `EXPOSE`, `USER`, `ENTRYPOINT`, `CMD`, `LABEL` and `HEALTHCHECK` only change the configuration. This matters because only layers with files add size, and a file deleted in a later layer still takes up space in the earlier one.

**2. Why does the order of the instructions matter?**
When one layer changes, all the layers after it are rebuilt. If the source code is copied before the dependencies are downloaded, every code change downloads them again. What changes rarely has to go first, and what changes often has to go last.

**3. What is the difference between `ENTRYPOINT` and `CMD`, and between `ENV` and `ARG`?**
`ENTRYPOINT` is the program that the container runs, and `CMD` contains its default arguments, which are replaced by whatever is written after the image name in `docker run`. `ARG` exists only during the build, while `ENV` also exists in the running container. Neither is suitable for secrets, because both can be read later from the image.

## Task 3: The naive Dockerfile

| Image | Disk usage | Content size | User | Rebuild after adding a comment to the code |
|-------|------------|--------------|------|--------------------------------------------|
| `demo-dotnet:naive` | 1.34 GB | 366 MB | root | 9.9 s |
| `demo-java:naive` | 1.07 GB | 355 MB | root | 24.9 s |

Content size is the compressed size, which is what a registry stores. Disk usage also includes the unpacked layers.

### `docker history`

`demo-dotnet:naive`:

```text
0B | ENTRYPOINT ["dotnet" "out/DemoApi.dll"]
0B | ENV ASPNETCORE_HTTP_PORTS=8080
6.77MB | RUN /bin/sh -c dotnet publish src/DemoApi/De...
17.2MB | COPY . . # buildkit
8.19kB | WORKDIR /app
53.1MB | RUN /bin/sh -c powershell_version=7.6.11    ...
81.9kB | RUN /bin/sh -c ln -s /usr/share/dotnet/dnx /...
18.6MB | COPY /PowerShell.Linux.x64.7.6.11.nupkg / # ...
548MB | COPY /dotnet /usr/share/dotnet # buildkit
81.7MB | RUN /bin/sh -c apt-get update     && apt-get...
0B | ENV DOTNET_GENERATE_ASPNET_CERTIFICATE=false...
27.5MB | COPY /dotnet /usr/share/dotnet # buildkit
0B | ENV ASPNET_VERSION=10.0.16
12.3kB | RUN /bin/sh -c ln -s /usr/share/dotnet/dotne...
83.2MB | COPY /dotnet /usr/share/dotnet # buildkit
0B | ENV DOTNET_VERSION=10.0.16
77.8kB | RUN /bin/sh -c groupadd         --gid=$APP_U...
45.7MB | RUN /bin/sh -c apt-get update     && apt-get...
0B | ENV APP_UID=1654 ASPNETCORE_HTTP_PORTS=8080 ...
0B | /bin/sh -c #(nop)  CMD ["/bin/bash"]
87.7MB | /bin/sh -c #(nop) ADD file:3b58d3a6b953feba5...
0B | /bin/sh -c #(nop)  LABEL org.opencontainers....
0B | /bin/sh -c #(nop)  ARG LAUNCHPAD_BUILD_ARCH
0B | /bin/sh -c #(nop)  ARG RELEASE
```

`demo-java:naive` (empty layers added by the Ubuntu build tool `umoci` are omitted):

```text
0B | ENTRYPOINT ["java" "-jar" "target/demo-0.0.1...
0B | EXPOSE 8080/tcp
94.8MB | RUN /bin/sh -c mvn -B -ntp package -DskipTes...
20.6MB | COPY . . # buildkit
8.19kB | WORKDIR /app
0B | CMD ["mvn"]
0B | ENTRYPOINT ["/usr/local/bin/mvn-entrypoint.s...
0B | ENV MAVEN_CONFIG=/root/.m2
0B | ARG USER_HOME_DIR=/root
12.3kB | RUN /bin/sh -c ln -s ${MAVEN_HOME}/bin/mvn /...
20.5kB | COPY /usr/local/bin/mvn-entrypoint.sh /usr/l...
10.9MB | COPY /usr/share/maven /usr/share/maven # bui...
0B | ENV MAVEN_HOME=/usr/share/maven
0B | LABEL org.opencontainers.image.description=A...
0B | LABEL org.opencontainers.image.url=https://g...
0B | LABEL org.opencontainers.image.source=https:...
0B | LABEL org.opencontainers.image.title=Apache ...
92.9MB | RUN /bin/sh -c apt-get update   && apt-get i...
0B | CMD ["jshell"]
0B | ENTRYPOINT ["/__cacert_entrypoint.sh"]
12.3kB | COPY --chmod=755 entrypoint.sh /__cacert_ent...
12.3kB | RUN /bin/sh -c set -eux;     echo "Verifying...
309MB | RUN /bin/sh -c set -eux;     ARCH="$(dpkg --...
0B | ENV JAVA_VERSION=jdk-21.0.13.1+2
73MB | RUN /bin/sh -c set -eux;     apt-get update;...
0B | ENV LANG=en_US.UTF-8 LANGUAGE=en_US:en LC_AL...
0B | ENV PATH=/opt/java/openjdk/bin:/usr/local/sb...
0B | ENV JAVA_HOME=/opt/java/openjdk
12.3kB | umoci raw add-layer --image /home/buildd/roc...
117MB | umoci raw add-layer --image /home/buildd/roc...
```

### Questions

**Which layer is the largest, and why does a runtime image contain the whole SDK, the source code and the `obj/` folders?**
In the .NET image, the largest layer is the SDK, with 548 MB. In the Java image, it is the JDK, with 309 MB. The image contains everything because it has a single stage: the tools used to build the application stay in the final image, and `COPY . .` copies the source code together with `bin/`, `obj/` and `target/`. That `COPY` takes 17.2 MB in .NET and 20.6 MB in Java, although only the source code is needed.

**Which user does the application run as?**
As root: `docker run --rm --entrypoint id demo-dotnet:naive` prints `uid=0(root)`, and the Java image gives the same result.

**Problems of these images**

1. **Size:** more than 1 GB to run a very small application. They take longer to download and to deploy.
2. **Security, user:** the application runs as root, so an attacker who takes control of it has all the permissions inside the container.
3. **Security, content:** compilers, package managers and the source code are available to that attacker. Each extra program can also have its own vulnerabilities.
4. **Speed:** adding one comment changes the `COPY . .` layer, so the dependencies are downloaded again.
5. **Unwanted files:** without `.dockerignore`, any local file, such as an `.env` with passwords, would end up in the image.

## Task 4: The layer cache and `.dockerignore`

### Breaking the cache of the naive image

Building the naive image again without changes took every step from the cache. After adding one comment to `Program.cs`, `COPY . .` and `RUN dotnet publish` were executed again. The NuGet restore is part of `dotnet publish`, so it was repeated too, although the dependencies had not changed.

### `.dockerignore`

The size of the `COPY . .` layer shows how the build context shrank:

| Application | Without `.dockerignore` | With `.dockerignore` |
|-------------|-------------------------|----------------------|
| .NET | 17.2 MB | 69.6 kB |
| Java | 20.6 MB | 123 kB |

The rest was compiled output (`bin/`, `obj/`, `publish/` and `target/`), which the build creates again inside the image. Besides being faster, `.dockerignore` prevents an `.env` file or an old local build from ending up in the image.

The whole image is still 1.31 GB, because the SDK stays in it. `.dockerignore` and the order of the instructions improve the build, not the final size.

### Order of the instructions

`Dockerfile.cache` copies the `.csproj` and restores the packages before it copies the source code. Results of rebuilding after each change:

| Change | `COPY ...csproj` | `RUN dotnet restore` | `COPY src/DemoApi/` | `RUN dotnet publish` | Time |
|--------|------------------|----------------------|---------------------|----------------------|------|
| Nothing (rebuild) | CACHED | CACHED | CACHED | CACHED | 1.6 s |
| Edit `Program.cs` | CACHED | CACHED | rebuilt | rebuilt | 7.5 s |
| Add a NuGet package to the `.csproj` | rebuilt | rebuilt | rebuilt | rebuilt | 11.9 s |
| Change the base image tag | rebuilt | rebuilt | rebuilt | rebuilt | 37.7 s |

For the last row I used the tag `10.0-alpine`, because the SDK images do not use version numbers like `10.0.0`. Its time includes downloading the new base image.

**Conclusion.** The most expensive change is the base image, because it is the first layer: everything after it is rebuilt, and the image itself has to be downloaded. Adding a package comes next, because it repeats the restore and everything below it. The most frequent change, editing the code, only repeats the last two steps. That is why what changes rarely has to be at the top of the Dockerfile.

## Task 5: Multi-stage builds

### Comparison

| Image | Disk usage | Content size | Contains SDK/JDK/Maven? | Runs as root? | Rebuild after editing a source file |
|-------|------------|--------------|--------------------------|---------------|-------------------------------------|
| `demo-dotnet:naive` | 1.34 GB | 366 MB | Yes, the SDK | Yes | 9.9 s |
| `demo-dotnet:cache` | 1.31 GB | 360 MB | Yes, the SDK | Yes | 7.5 s |
| `demo-dotnet:multistage` | 343 MB | 98 MB | No, only the ASP.NET runtime | No (`app`, 1654) | 8.5 s |
| `demo-java:naive` | 1.07 GB | 355 MB | Yes, the JDK and Maven | Yes | 24.9 s |
| `demo-java:multistage` | 496 MB | 134 MB | No, only the JRE | No (`app`, 999) | 8.9 s |

The final images take 74% less space in .NET and 54% less in Java. Rebuilding the Java image is almost three times faster, because its dependencies stay in the cache. In .NET, the multi-stage image takes about the same time as `demo-dotnet:cache`: the speed comes from the order of the instructions, and the size from the second stage.

### `docker history`

`demo-dotnet:multistage`:

```text
0B | ENTRYPOINT ["dotnet" "DemoApi.dll"]
0B | USER 1654
0B | EXPOSE 8080/tcp
971kB | COPY /app/publish . # buildkit
8.19kB | WORKDIR /app
27.5MB | COPY /dotnet /usr/share/dotnet # buildkit
0B | ENV ASPNET_VERSION=10.0.16
12.3kB | RUN /bin/sh -c ln -s /usr/share/dotnet/dotne...
83.2MB | COPY /dotnet /usr/share/dotnet # buildkit
0B | ENV DOTNET_VERSION=10.0.16
77.8kB | RUN /bin/sh -c groupadd         --gid=$APP_U...
45.7MB | RUN /bin/sh -c apt-get update     && apt-get...
0B | ENV APP_UID=1654 ASPNETCORE_HTTP_PORTS=8080 ...
0B | /bin/sh -c #(nop)  CMD ["/bin/bash"]
87.7MB | /bin/sh -c #(nop) ADD file:3b58d3a6b953feba5...
0B | /bin/sh -c #(nop)  LABEL org.opencontainers....
0B | /bin/sh -c #(nop)  ARG LAUNCHPAD_BUILD_ARCH
0B | /bin/sh -c #(nop)  ARG RELEASE
```

`demo-java:multistage` (empty `umoci` layers are omitted):

```text
0B | ENTRYPOINT ["java" "-jar" "app.jar"]
0B | EXPOSE 8080/tcp
0B | USER app
20.3MB | COPY /build/target/*.jar app.jar # buildkit
41kB | RUN /bin/sh -c groupadd --system app && user...
8.19kB | WORKDIR /app
0B | ENTRYPOINT ["/__cacert_entrypoint.sh"]
12.3kB | COPY --chmod=755 entrypoint.sh /__cacert_ent...
12.3kB | RUN /bin/sh -c set -eux;     echo "Verifying...
166MB | RUN /bin/sh -c set -eux;     ARCH="$(dpkg --...
0B | ENV JAVA_VERSION=jdk-21.0.13.1+2
58.1MB | RUN /bin/sh -c set -eux;     apt-get update;...
0B | ENV LANG=en_US.UTF-8 LANGUAGE=en_US:en LC_AL...
0B | ENV PATH=/opt/java/openjdk/bin:/usr/local/sb...
0B | ENV JAVA_HOME=/opt/java/openjdk
12.3kB | umoci raw add-layer --image /home/buildd/roc...
117MB | umoci raw add-layer --image /home/buildd/roc...
```

### Questions

**1. Why is the JDK needed in the build stage, but a JRE is enough in the final one?**
The JDK contains the compiler, which turns the `.java` files into bytecode. The final image receives the compiled `.jar`, so it only needs the JRE, the part that runs it.

**2. Why are tests skipped inside the image build?**
They would make every build slower, and they are not part of what is delivered. It is acceptable only if the tests run somewhere else before the image is published. In Task 6 they get their own stage.

**3. Why does `COPY pom.xml .` with `dependency:go-offline` go before `COPY src ./src`?**
Because the dependencies change much less often than the code. While `pom.xml` stays the same, the downloaded libraries are taken from the cache.

**4. Which instructions of the final stage only change metadata, and which add files?**
`EXPOSE`, `USER` and `ENTRYPOINT` only change metadata (0 B in the history). `COPY --from=build` adds the application: 971 kB in .NET and 20.3 MB in Java. `RUN groupadd` adds 41 kB in Java, because it modifies the files that list the users, and `WORKDIR` creates the folder.

**5. What happens to the `build` stage when the build finishes?**
It is not in the final image: `docker history` shows neither the SDK, nor Maven, nor the source code. Its layers stay only in the local build cache, to speed up the next build.

### Annotated Dockerfile

`dotnet-app/Dockerfile`, as it was in Task 5. "Cached" means that the step is taken from the cache when only the source code changes.

```dockerfile
# Uses the current version of the Dockerfile syntax. Not a layer.
# syntax=docker/dockerfile:1

# Starts the build stage from the SDK image, which has the compiler. Layers of the base image. Cached.
FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
# Creates /src and works from there. Only an empty folder. Cached.
WORKDIR /src
# Copies the settings shared by all projects. Layer with files. Cached.
COPY Directory.Build.props ./
# Copies only the list of dependencies. Layer with files. Cached.
COPY src/DemoApi/DemoApi.csproj src/DemoApi/
# Downloads the NuGet packages. Layer with files. Cached, and this is what saves time.
RUN dotnet restore src/DemoApi/DemoApi.csproj
# Copies the source code. Layer with files. Rebuilt, because the code changed.
COPY src/DemoApi/ src/DemoApi/
# Compiles and prepares the files to deliver, without downloading again. Layer with files. Rebuilt.
RUN dotnet publish src/DemoApi/DemoApi.csproj \
        -c Release -o /app/publish --no-restore

# Starts the final image from the small runtime image, without the SDK. Layers of the base image. Cached.
FROM mcr.microsoft.com/dotnet/aspnet:10.0 AS final
# Creates /app and works from there. Only an empty folder. Cached.
WORKDIR /app
# Takes only the published files from the build stage. Layer with files. Rebuilt.
COPY --from=build /app/publish .
# Documents the port of the application. Metadata; it does not publish the port.
EXPOSE 8080
# Runs the application as the user "app" and not as root. Metadata.
USER $APP_UID
# Program that the container runs, in exec form so that it receives the stop signal. Metadata.
ENTRYPOINT ["dotnet", "DemoApi.dll"]
```

## Task 6: Build parameters, test stage and BuildKit features

### Build arguments and labels

The version is passed when building, without editing the Dockerfile:

```text
$ docker build --build-arg APP_VERSION=0.1.0 -t demo-dotnet:0.1.0 dotnet-app
$ docker image inspect demo-dotnet:0.1.0 --format '{{json .Config.Labels}}'
{"org.opencontainers.image.description":"Demo API",
 "org.opencontainers.image.licenses":"MIT",
 "org.opencontainers.image.source":"https://github.com/IbaiZJ/docker-build-demo",
 "org.opencontainers.image.version":"0.1.0"}
```

**Why must `APP_VERSION` be declared in both stages?** An `ARG` only exists in the stage where it is declared. The `build` stage uses it for the version of the DLL, and the `final` stage for the label. If it is missing in `final`, the build does not fail, but the version label is empty. `DOTNET_VERSION` is declared before the first `FROM`, so it can only be used in the `FROM` lines.

### Test stage

`docker build --target test` runs the tests. A normal build skips that stage, because the final image does not depend on it.

I made a test fail on purpose with `Assert.Equal(4, 2 + 3)`, and the build stopped:

```text
Assert.Equal() Failure: Values differ
Expected: 4
Actual:   5
Failed!  - Failed:     1, Passed:     0, Skipped:     0, Total:     1
ERROR: failed to build: failed to solve: process "/bin/sh -c dotnet test
tests/DemoApi.Tests/DemoApi.Tests.csproj -c Release" did not complete successfully: exit code: 1
```

A pipeline can use that exit code to stop before publishing the image.

**Advantage of testing inside the Docker build:** the tests always run with the same SDK and the same operating system, on any computer. In my case they run although .NET is not installed.
**Downside:** the test reports stay inside the build and are harder to get out, and the tests run again every time the code changes, which makes the build slower.

### Cache mount

Time to rebuild the Java image after adding a dependency to `pom.xml`:

| Variant | Time |
|---------|------|
| Without cache mount | 62.1 s |
| With `--mount=type=cache,target=/root/.m2` | 16.0 s |

Without the mount, changing `pom.xml` invalidates the layer and all the libraries are downloaded again. With it, Maven finds the libraries it already had and only downloads the new one. The mount is not part of the image, so it survives a cache miss and does not add size.

### Secrets

With `ARG`, the value can be read by anyone who has the image:

```text
$ docker history --no-trunc leak-demo
RUN |1 TOKEN=abc123 /bin/sh -c echo "using token" > /dev/null # buildkit
ARG TOKEN=abc123
```

With a secret mount, the build could read the value, but the history only shows the command:

```text
$ docker history --no-trunc secret-demo
RUN /bin/sh -c echo "token length: $(wc -c < /run/secrets/demo_token)" # buildkit
```

The file with the secret only exists while that `RUN` is executed, and it is not saved in any layer. It is also listed in `.gitignore`, so that it cannot be committed by mistake.

## Task 7: Tagging, publishing and running the image

Published package: [ghcr.io/ibaizj/demo-dotnet](https://github.com/users/IbaiZJ/packages/container/package/demo-dotnet).

### Tags

```text
IMAGE                                    ID             DISK USAGE   CONTENT SIZE
ghcr.io/ibaizj/demo-dotnet:0.1           328a06ae2207        343MB           98MB
ghcr.io/ibaizj/demo-dotnet:0.1.0         328a06ae2207        343MB           98MB
ghcr.io/ibaizj/demo-dotnet:latest        328a06ae2207        343MB           98MB
ghcr.io/ibaizj/demo-dotnet:sha-3faf5e0   328a06ae2207        343MB           98MB
```

The four tags have the same ID: they are four names for one image. `0.1.0` and `sha-3faf5e0` should never change, because they mean one release and one commit. `0.1` and `latest` move to the newest version.

### Tags and digests

To see how a tag moves, I pushed two different images with the same tag, `tag-test`. I did not use `0.1.0`, so that the published version stays intact.

```text
old sha256:328a06ae22071d7fc27b821443dff0cace494227c09cea5de240d489f0215efa
new sha256:b5fe427b12ddf5be293fd982fcbb22d89267d1ee3d322f65d99caf391262661f
```

**What happened to the old image and to the digest?** The tag now points to the new image, which has another digest. The old image was not deleted from the registry and can still be run with its digest:

```bash
docker run --rm -p 8080:8080 ghcr.io/ibaizj/demo-dotnet@sha256:328a06ae22071d7fc27b821443dff0cace494227c09cea5de240d489f0215efa
```

**Why is it safer to run by digest than by tag?** The digest is calculated from the content, so it always gives exactly the same image. With a tag, someone can replace the image, by mistake or on purpose, and the same command would run something different.

### Ports

**What does `-p 8080:8080` mean?** The left side is the port on my computer, and the right side is the port inside the container.

**What happens with `-p 9090:8081` if the application listens on 8080?** The container starts, but the application does not answer. Requests to port 9090 of the computer go to port 8081 of the container, where nothing is listening. `-p 9090:8080` would be correct.

## Task 8: The hospital project

The API and the web interface have multi-stage Dockerfiles, a `.dockerignore` file, a non-root user, pinned base images and labels. The commands, the image sizes and the decisions are explained in [docker-build.md](docker-build.md).
