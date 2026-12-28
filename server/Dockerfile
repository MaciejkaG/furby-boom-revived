FROM --platform=$BUILDPLATFORM golang:1.27-alpine AS build
WORKDIR /src
COPY . .
ARG TARGETOS TARGETARCH
RUN CGO_ENABLED=0 GOOS=$TARGETOS GOARCH=$TARGETARCH go build -trimpath -ldflags="-s -w" -o /furbyserver .

FROM scratch
COPY --from=build /furbyserver /furbyserver
# Mount your own file over this one to change the FurMail messages.
COPY content/furmail.yaml /furmail.yaml
USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["/furbyserver", "-addr", "0.0.0.0:8080", "-furmail", "/furmail.yaml"]
