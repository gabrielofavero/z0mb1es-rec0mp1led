#!/bin/sh
set -eu
repo=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
cd "$repo"
if [ -x "$repo/out/tooling/dotnet/dotnet" ]; then
  export PATH="$repo/out/tooling/dotnet:$PATH"
fi
export DEVELOPER_DIR=${DEVELOPER_DIR:-/Applications/Xcode.app/Contents/Developer}
[ "$(dotnet --version)" = 10.0.302 ] || { echo 'Requires .NET SDK 10.0.302' >&2; exit 1; }
xcode=$(xcodebuild -version)
case "$xcode" in
  'Xcode 27.2
Build version '*) ;;
  *) echo 'Requires full Xcode 27.2.' >&2; exit 1 ;;
esac
dotnet workload list | rg '26\.0\.11017' >/dev/null || {
  echo 'Requires iOS workload manifest 26.0.11017; install with --skip-manifest-update using the pinned SDK.' >&2; exit 1;
}
sh installer/ios/native/build.sh
test -f out/ios/native/converter-identity.txt
project=src/Port.IosProbe/Port.IosProbe.csproj
dotnet restore "$project"
dotnet build "$project" -t:Rebuild -c Release --no-restore \
  -p:EnableCodeSigning=false -p:BuildIpa=true \
  -p:UseInterpreter=true -p:PublishAot=false -p:TrimMode=copy \
  -bl:out/ios/probe-build.binlog
dotnet run --project tests/IosProbe.Checks -c Release -- --bundle \
  src/Port.IosProbe/bin/Release/net10.0-ios26.0/ios-arm64/Z0MB1ES-execution-probe.ipa
python3 installer/ios/audit-probe.py
