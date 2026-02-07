"use client";

import { useState } from "react";
import { Loader2 } from "lucide-react";

interface QueryInputProps {
    onSearch: (query: string, taskType: string) => void;
    isLoading: boolean;
}

export default function QueryInput({ onSearch, isLoading }: QueryInputProps) {
    const [query, setQuery] = useState("");
    const [taskType, setTaskType] = useState("argument_generation");

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (query.trim()) {
            onSearch(query, taskType);
        }
    };

    return (
        <div className="w-full max-w-2xl mx-auto p-4 bg-white dark:bg-zinc-900 rounded-xl shadow-lg border border-gray-200 dark:border-zinc-800">
            <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                    <label className="block text-sm font-medium mb-1 text-gray-700 dark:text-gray-300">
                        Task Type
                    </label>
                    <select
                        value={taskType}
                        onChange={(e) => setTaskType(e.target.value)}
                        className="w-full p-2 rounded-md border border-gray-300 dark:border-zinc-700 bg-transparent"
                    >
                        <option value="argument_generation">Argument Generation</option>
                        <option value="document_drafting">Document Drafting</option>
                        <option value="cross_examination">Cross-Examination Questions</option>
                        <option value="case_search">Case Search</option>
                    </select>
                </div>

                <div>
                    <label className="block text-sm font-medium mb-1 text-gray-700 dark:text-gray-300">
                        Your Legal Query
                    </label>
                    <textarea
                        value={query}
                        onChange={(e) => setQuery(e.target.value)}
                        className="w-full p-3 h-32 rounded-md border border-gray-300 dark:border-zinc-700 bg-transparent focus:ring-2 focus:ring-blue-500 outline-none resize-none"
                        placeholder="Describe your case facts, legal issue, or document requirements..."
                    />
                </div>

                <button
                    type="submit"
                    disabled={isLoading || !query.trim()}
                    className="w-full py-3 px-4 bg-blue-600 hover:bg-blue-700 text-white font-medium rounded-md transition-colors flex items-center justify-center disabled:opacity-50 disabled:cursor-not-allowed"
                >
                    {isLoading ? (
                        <>
                            <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                            Processing...
                        </>
                    ) : (
                        "Analyze & Generate"
                    )}
                </button>
            </form>
        </div>
    );
}
