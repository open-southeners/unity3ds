// Independent sample runtime. Opaque vertex colors only; no Unity Player/C#.
#include <3ds.h>
#include <citro3d.h>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <sys/stat.h>
#include "content.h"
#include "vshader_shbin.h"

int main() {
    osSetSpeedupEnable(true); // safe fallback on original models
    const u64 startup = svcGetSystemTick();
    gfxInitDefault();
    consoleInit(GFX_BOTTOM, nullptr);
    if (R_FAILED(romfsInit())) { gfxExit(); return 1; }
    char source[66] = {};
    FILE* identity = std::fopen("romfs:/source-id.txt", "rb");
    if (!identity || std::fread(source, 1, 64, identity) != 64) {
        if (identity) std::fclose(identity);
        romfsExit(); gfxExit(); return 1;
    }
    std::fclose(identity);
    if (!C3D_Init(C3D_DEFAULT_CMDBUF_SIZE)) { romfsExit(); gfxExit(); return 1; }
    auto* top = C3D_RenderTargetCreate(240, 400, GPU_RB_RGBA8, GPU_RB_DEPTH24_STENCIL8);
    if (!top) { C3D_Fini(); romfsExit(); gfxExit(); return 1; }
    constexpr u32 transfer = GX_TRANSFER_FLIP_VERT(0) | GX_TRANSFER_OUT_TILED(0) | GX_TRANSFER_RAW_COPY(0) |
        GX_TRANSFER_IN_FORMAT(GX_TRANSFER_FMT_RGBA8) | GX_TRANSFER_OUT_FORMAT(GX_TRANSFER_FMT_RGB8) | GX_TRANSFER_SCALING(GX_TRANSFER_SCALE_NO);
    C3D_RenderTargetSetOutput(top, GFX_TOP, GFX_LEFT, transfer);
    auto* shader = DVLB_ParseFile(reinterpret_cast<u32*>(const_cast<u8*>(vshader_shbin)), vshader_shbin_size);
    shaderProgram_s program;
    shaderProgramInit(&program);
    shaderProgramSetVsh(&program, &shader->DVLE[0]);
    C3D_BindProgram(&program);
    const int uniform = shaderInstanceGetUniformLocation(program.vertexShader, "projection");
    auto* attributes = C3D_GetAttrInfo();
    AttrInfo_Init(attributes);
    AttrInfo_AddLoader(attributes, 0, GPU_FLOAT, 3);
    AttrInfo_AddLoader(attributes, 1, GPU_FLOAT, 3);
    auto* env = C3D_GetTexEnv(0);
    C3D_TexEnvInit(env);
    C3D_TexEnvSrc(env, C3D_Both, GPU_PRIMARY_COLOR);
    C3D_TexEnvFunc(env, C3D_Both, GPU_REPLACE);
    C3D_CullFace(GPU_CULL_NONE); // sample coordinate conversion is double-sided
    C3D_DepthTest(true, GPU_GEQUAL, GPU_WRITE_ALL);
    Vertex* vertices = static_cast<Vertex*>(linearAlloc(sizeof(authored)));
    if (!vertices) { C3D_Fini(); romfsExit(); gfxExit(); return 1; }
    std::memcpy(vertices, authored, sizeof(authored));
    GSPGPU_FlushDataCache(vertices, sizeof(authored));
    mkdir("sdmc:/3ds", 0777);
    mkdir("sdmc:/3ds/scenebits-prefab-sample", 0777);
    FILE* telemetry = std::fopen("sdmc:/3ds/scenebits-prefab-sample/session.csv", "w");
    if (telemetry) { std::fprintf(telemetry, "source_id,frame,elapsed_ms\n%s,0,0\n", source); std::fflush(telemetry); }
    std::printf("\x1b[1;1HNative Prefab Sample 0.6.0\n%.16s\nTriangles: %u\nA: pause rotation\nLeft/Right: rotate\nSTART: exit\n", source, unsigned(sizeof(authored) / sizeof(Vertex) / 3));
    float angle = 0;
    bool paused = false;
    unsigned frame = 0;
    u64 previous = svcGetSystemTick();
    while (aptMainLoop()) {
        hidScanInput();
        const u32 down = hidKeysDown(), held = hidKeysHeld();
        if (down & KEY_START) break;
        if (down & KEY_A) paused = !paused;
        const u64 now = svcGetSystemTick();
        const float seconds = float(double(now - previous) / (CPU_TICKS_PER_MSEC * 1000.0));
        previous = now;
        angle += seconds * .0174532925f * (paused ? 0 : rotationSpeed);
        angle += seconds * ((held & KEY_RIGHT ? 1 : 0) - (held & KEY_LEFT ? 1 : 0));
        C3D_Mtx projection, model, combined;
        Mtx_OrthoTilt(&projection, -2.0f, 2.0f, -1.2f, 1.2f, -4.0f, 4.0f, true);
        Mtx_Identity(&model);
        Mtx_RotateY(&model, angle, true);
        Mtx_Multiply(&combined, &projection, &model);
        if (!C3D_FrameBegin(C3D_FRAME_SYNCDRAW)) continue;
        C3D_RenderTargetClear(top, C3D_CLEAR_ALL, 0x17324FFF, 0);
        C3D_FrameDrawOn(top);
        C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, uniform, &combined);
        auto* buffers = C3D_GetBufInfo();
        BufInfo_Init(buffers);
        BufInfo_Add(buffers, vertices, sizeof(Vertex), 2, 0x10);
        C3D_DrawArrays(GPU_TRIANGLES, 0, sizeof(authored) / sizeof(Vertex));
        C3D_FrameEnd(0);
        if (++frame % 60 == 0 && telemetry) {
            std::fprintf(telemetry, "%s,%u,%.3f\n", source, frame, double(now - startup) / CPU_TICKS_PER_MSEC);
            std::fflush(telemetry);
        }
    }
    if (telemetry) std::fclose(telemetry);
    if (C3D_FrameBegin(C3D_FRAME_SYNCDRAW)) C3D_FrameEnd(0);
    linearFree(vertices);
    shaderProgramFree(&program);
    DVLB_Free(shader);
    C3D_RenderTargetDelete(top);
    C3D_Fini();
    romfsExit();
    gfxExit();
    return 0;
}
