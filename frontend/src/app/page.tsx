"use client";

import { useState } from "react";
import QueryInput from "../components/QueryInput";
import { AlertCircle, CheckCircle2 } from "lucide-react";

export default function Home() {
    const [isLoading, setIsLoading] = useState(false);
    const [result, setResult] = useState<any>(null);
    const [error, setError] = useState<string | null>(null);

    const handleSearch = async (query: string, taskType: string) => {
        setIsLoading(true);
        setError(null);
        setResult(null);

        try {
            const response = await fetch("http://localhost:8000/api/v1/process", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    query,
                    task_type: taskType,
                }),
            });

            if (!response.ok) {
                throw new Error("Failed to process query");
            }

            const data = await response.json();
            setResult(data);
        } catch (err) {
            setError("An error occurred while communicating with the legal AI server.");
            console.error(err);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <main className="flex min-h-screen flex-col items-center p-8 bg-gray-50 dark:bg-black text-gray-900 dark:text-gray-100">
            <div className="z-10 max-w-5xl w-full flex flex-col items-center gap-8">
                <header className="text-center space-y-4 pt-10">
                    <h1 className="text-5xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-600 to-indigo-600 dark:from-blue-400 dark:to-indigo-400">
                        Liznr Legal AI
                    </h1>
                    <p className="text-xl text-gray-600 dark:text-gray-400 max-w-2xl mx-auto">
                        Advanced legal reasoning, drafting, and research assistance grounded in Indian Law.
                    </p>
                </header>

                <QueryInput onSearch={handleSearch} isLoading={isLoading} />

                {error && (
                    <div className="w-full max-w-2xl p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg flex items-center gap-3 text-red-800 dark:text-red-200">
                        <AlertCircle className="h-5 w-5" />
                        <p>{error}</p>
                    </div>
                )}

                {result && (
                    <div className="w-full max-w-4xl space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
                        <div className="p-6 bg-white dark:bg-zinc-900 rounded-xl shadow-lg border border-gray-200 dark:border-zinc-800">
                            <div className="flex items-center gap-2 mb-4">
                                <div className={`
                  px-3 py-1 rounded-full text-xs font-medium uppercase tracking-wider
                  ${result.step === 'success' ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400' :
                                        result.step === 'clarification' ? 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400' :
                                            'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400'}
                `}>
                                    {result.step.replace('_', ' ')}
                                </div>
                            </div>

                            {result.message && (
                                <p className="text-lg font-medium mb-4">{result.message}</p>
                            )}

                            {result.step === 'success' && (
                                <div className="prose dark:prose-invert max-w-none">
                                    <div className="whitespace-pre-wrap">{result.data.response}</div>

                                    {result.data.citations && result.data.citations.length > 0 && (
                                        <div className="mt-8 pt-4 border-t border-gray-200 dark:border-zinc-800">
                                            <h3 className="text-sm font-semibold uppercase text-gray-500 mb-3">Citations</h3>
                                            <div className="flex flex-wrap gap-2">
                                                {result.data.citations.map((cite: string, i: number) => (
                                                    <span key={i} className="px-2 py-1 bg-blue-50 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300 rounded text-xs">
                                                        {cite}
                                                    </span>
                                                ))}
                                            </div>
                                        </div>
                                    )}
                                </div>
                            )}

                            {result.step === 'clarification' && (
                                <div className="space-y-4">
                                    <p className="text-gray-600 dark:text-gray-400">
                                        The system needs more information to proceed with {result.data.extracted_data.task_type || "your request"}.
                                    </p>
                                    <div className="grid gap-4 md:grid-cols-2">
                                        {result.data.missing_fields?.map((field: string) => (
                                            <div key={field} className="p-3 border border-orange-200 dark:border-orange-900/50 bg-orange-50 dark:bg-orange-900/10 rounded-md">
                                                <span className="font-medium capitalize text-orange-800 dark:text-orange-200">Missing: {field.replace('_', ' ')}</span>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}
                        </div>
                    </div>
                )}
            </div>
        </main>
    );
}
