# RixEngine Android SDK ProGuard/R8 规则（参考）
#
# SDK 自带 consumer rules，随 AAR 自动合入，宿主通常无需手动 keep。
# 本文件仅为有自定义混淆需求时提供参考起点；若不确定，保持默认即可。
#
# 如需保留行号便于排查崩溃：
#-keepattributes SourceFile,LineNumberTable
#-renamesourcefileattribute SourceFile
