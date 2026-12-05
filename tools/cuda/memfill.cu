// memfill.cu (orrery): fill a CUDA card's memory, as much of it as the card will give, and prove every word.
//
// Paul, 4 December 2026, the first evening of saskatchewan's RTX 4060 Ti under Alpine CUDA mode: "can we see some
// example output from cuda. can we have a large job to fill its full memory. maybe even 16GB?"
//
// It asks the card what is free, keeps MARGIN back for the driver's own allocations, and takes the rest in 1 GiB
// pieces. Then, pass after pass until SECONDS have gone by, it writes every 32-bit word with a pattern made from the
// word's own address and the pass's number, reads every word back, and counts the words that differ. Each pass
// prints its seconds and its bandwidth. The pattern changes every pass, so a word that kept an old value is caught.
//
// THE CARD'S 16 GB IS NOT ALL A PROGRAM'S. The GSP firmware, the driver's context and the display take their part
// first; what is left is what cudaMemGetInfo calls free, and that is what this takes.
//
// Build and run in Alpine CUDA mode (as the user, no root):
//   cuda-run nvcc -O3 -arch=sm_89 -o memfill memfill.cu && cuda-run ./memfill [SECONDS [MARGIN_MB]]
// On Ubuntu (the Pascal cards), the same with /usr/local/cuda/bin/nvcc and -arch=sm_61, and no cuda-run.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <cuda_runtime.h>

#define CK(x) do { cudaError_t e_ = (x); if (e_ != cudaSuccess) { \
    fprintf(stderr, "%s: %s\n", #x, cudaGetErrorString(e_)); exit(1); } } while (0)

static const double GIB = 1073741824.0;

// A word's value: its address in the whole fill and the pass, mixed so neighbours and passes all differ.
__device__ __forceinline__ uint32_t pattern(uint64_t i, uint32_t pass) {
    uint32_t x = (uint32_t)i * 0x9e3779b1u ^ (uint32_t)(i >> 32) * 0x85ebca6bu ^ pass * 0xc2b2ae35u;
    x ^= x >> 16; x *= 0x7feb352du; x ^= x >> 15; x *= 0x846ca68bu; x ^= x >> 16;
    return x;
}

__global__ void fill(uint32_t* p, size_t n, uint64_t base, uint32_t pass) {
    for (size_t i = blockIdx.x * (size_t)blockDim.x + threadIdx.x; i < n; i += (size_t)gridDim.x * blockDim.x)
        p[i] = pattern(base + i, pass);
}

__global__ void check(const uint32_t* p, size_t n, uint64_t base, uint32_t pass, unsigned long long* bad) {
    unsigned long long b = 0;
    for (size_t i = blockIdx.x * (size_t)blockDim.x + threadIdx.x; i < n; i += (size_t)gridDim.x * blockDim.x)
        b += p[i] != pattern(base + i, pass);
    if (b) atomicAdd(bad, b);
}

int main(int argc, char** argv) {
    double seconds = argc > 1 ? atof(argv[1]) : 60.0;
    size_t margin = (size_t)(argc > 2 ? atof(argv[2]) : 256.0) * 1048576;
    cudaDeviceProp pr;
    CK(cudaGetDeviceProperties(&pr, 0));
    int drv = 0, rt = 0;
    CK(cudaDriverGetVersion(&drv));
    CK(cudaRuntimeGetVersion(&rt));
    size_t free0 = 0, total = 0;
    CK(cudaMemGetInfo(&free0, &total));
    printf("%s, sm_%d%d, %d SMs, memory bus %d bits; driver CUDA %d.%d, runtime %d.%d\n", pr.name, pr.major, pr.minor,
           pr.multiProcessorCount, pr.memoryBusWidth, drv / 1000, drv % 1000 / 10, rt / 1000, rt % 1000 / 10);
    printf("the card: %.2f GiB in all, %.2f GiB free; %.0f MiB kept back for the driver\n", total / GIB, free0 / GIB, margin / 1048576.0);

    // The memory, in 1 GiB pieces until what is free less the margin is taken.
    size_t want = free0 > margin ? free0 - margin : 0, got = 0;
    std::vector<uint32_t*> piece;
    std::vector<size_t> words;
    while (got < want) {
        size_t b = want - got < (size_t)GIB ? want - got : (size_t)GIB;
        b &= ~(size_t)255;
        if (b == 0) break;
        uint32_t* p = nullptr;
        if (cudaMalloc(&p, b) != cudaSuccess) { cudaGetLastError(); break; }
        piece.push_back(p);
        words.push_back(b / 4);
        got += b;
        printf("  piece %2zu: %.2f GiB, %6.2f GiB taken\n", piece.size(), b / GIB, got / GIB);
        fflush(stdout);
    }
    size_t free1 = 0;
    CK(cudaMemGetInfo(&free1, &total));
    printf("taken: %.2f GiB in %zu pieces, %llu words; the card has %.0f MiB left\n", got / GIB, piece.size(),
           (unsigned long long)(got / 4), free1 / 1048576.0);

    unsigned long long* bad;
    CK(cudaMalloc(&bad, sizeof(unsigned long long)));
    int blocks = pr.multiProcessorCount * 32, threads = 256;
    cudaEvent_t a, b, c;
    CK(cudaEventCreate(&a)); CK(cudaEventCreate(&b)); CK(cudaEventCreate(&c));
    double spent = 0, best_w = 0, best_r = 0, moved = 0;
    unsigned long long wrong_all = 0, checked = 0;
    uint32_t pass = 0;
    while (spent < seconds) {
        pass++;
        CK(cudaMemset(bad, 0, sizeof(unsigned long long)));
        CK(cudaEventRecord(a));
        uint64_t base = 0;
        for (size_t k = 0; k < piece.size(); k++) { fill<<<blocks, threads>>>(piece[k], words[k], base, pass); base += words[k]; }
        CK(cudaEventRecord(b));
        base = 0;
        for (size_t k = 0; k < piece.size(); k++) { check<<<blocks, threads>>>(piece[k], words[k], base, pass, bad); base += words[k]; }
        CK(cudaEventRecord(c));
        CK(cudaEventSynchronize(c));
        CK(cudaGetLastError());
        float tw = 0, tr = 0;
        CK(cudaEventElapsedTime(&tw, a, b));
        CK(cudaEventElapsedTime(&tr, b, c));
        unsigned long long wrong = 0;
        CK(cudaMemcpy(&wrong, bad, sizeof wrong, cudaMemcpyDeviceToHost));
        double gw = got / (tw / 1e3) / 1e9, gr = got / (tr / 1e3) / 1e9;
        best_w = gw > best_w ? gw : best_w;
        best_r = gr > best_r ? gr : best_r;
        spent += (tw + tr) / 1e3;
        moved += 2.0 * got;
        wrong_all += wrong;
        checked += got / 4;
        if (pass <= 3 || pass % 25 == 0)
            printf("pass %4u: wrote %.2f GiB in %.3f s (%.0f GB/s), read and checked in %.3f s (%.0f GB/s): %llu words wrong\n",
                   pass, got / GIB, tw / 1e3, gw, tr / 1e3, gr, wrong);
        fflush(stdout);
    }
    printf("done: %u passes in %.1f s; %.1f TB moved; %llu words checked, %llu wrong; best write %.0f GB/s, best read %.0f GB/s\n",
           pass, spent, moved / 1e12, checked, wrong_all, best_w, best_r);
    for (uint32_t* p : piece) cudaFree(p);
    return wrong_all != 0;
}
