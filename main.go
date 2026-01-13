package main

import (
	"context"
	"fmt"
	"runtime"
	"runtime/debug"
	"time"

	bamlpkg "github.com/boundaryml/baml/engine/language_client_go/pkg"
	baml "github.com/invakid404/baml-memory-leak-test/baml_client"
)

func runBAML() {
	cr := bamlpkg.NewClientRegistry()
	cr.AddLlmClient("testis", "openai", map[string]any{
		"base_url": "http://localhost:4000/v1",
		"api_key":  "sk-dummy",
		"model":    "gpt-6",
	})
	cr.SetPrimaryClient("testis")

	onTick := func(ctx context.Context, reason bamlpkg.TickReason, funcLog bamlpkg.FunctionLog) bamlpkg.FunctionSignal {
		calls, callsErr := funcLog.Calls()
		if callsErr != nil {
			return nil
		}
		totalCalls := 0
		totalChunks := 0
		for _, call := range calls {
			streamCall, ok := call.(bamlpkg.LLMStreamCall)
			if !ok {
				continue
			}
			totalCalls++
			chunks, chunksErr := streamCall.SSEChunks()
			if chunksErr != nil {
				continue
			}
			totalChunks += len(chunks)
		}
		fmt.Printf("OnTick: %d calls, %d total chunks\n", totalCalls, totalChunks)
		return nil
	}

	ctx := context.Background()
	stream, err := baml.Stream.ExtractResume(
		ctx,
		`Vaibhav Gupta
vbv@boundaryml.com

Experience:
- Founder at BoundaryML
- CV Engineer at Google
- CV Engineer at Microsoft

Skills:
- Rust
- C++`,
		baml.WithClientRegistry(cr),
		baml.WithOnTick(onTick),
	)
	if err != nil {
		panic(fmt.Errorf("failed to call ExtractResume: %w", err))
	}

	for event := range stream {
		if event.IsError {
			panic(fmt.Errorf("stream error: %w", event.Error))
		}
		if event.IsFinal {
			result := event.Final()
			fmt.Printf("\nFinal - Name: %s, Email: %s\n", result.Name, result.Email)
			fmt.Printf("Final - Experience: %v\n", result.Experience)
			fmt.Printf("Final - Skills: %v\n", result.Skills)
		}
	}
}

func printMemStats(label string) {
	var m runtime.MemStats
	runtime.ReadMemStats(&m)
	fmt.Printf("[%s] Alloc: %d MB, Sys: %d MB, HeapInuse: %d MB, HeapReleased: %d MB\n",
		label,
		m.Alloc/1024/1024,
		m.Sys/1024/1024,
		m.HeapInuse/1024/1024,
		m.HeapReleased/1024/1024,
	)
}

func main() {
	printMemStats("Before BAML")

	fmt.Println("Press Enter to run BAML...")
	fmt.Scanln()

	runBAML()

	printMemStats("After BAML")

	fmt.Println("\nAll references released, forcing aggressive GC...")

	// Set GC to be very aggressive
	debug.SetGCPercent(10)

	for i := 0; i < 10; i++ {
		runtime.GC()
		debug.FreeOSMemory()
		fmt.Printf("GC cycle %d complete\n", i+1)
	}

	printMemStats("After GC")

	fmt.Println("\nRunning periodic GC every 2 seconds. Press Enter to exit...")
	go func() {
		for {
			time.Sleep(2 * time.Second)
			runtime.GC()
			debug.FreeOSMemory()
			printMemStats("Periodic GC")
		}
	}()

	fmt.Scanln()
}
