"use client";
import { useState, useEffect, useRef } from "react";
import { Phone, PhoneOff, Mic, Loader2 } from "lucide-react";

export default function USSDSimulator() {
    const [callStatus, setCallStatus] = useState<"IDLE" | "ACTIVE">("IDLE");
    const [ivrStep, setIvrStep] = useState<"LANG_SELECT" | "MAIN_MENU" | "DEPOSIT_VOICE" | "PROCESSING" | "END">("LANG_SELECT");
    const [screenText, setScreenText] = useState("Tap Call Button to Start");
    const [input, setInput] = useState("");

    // Force TTS load
    useEffect(() => {
        if ('speechSynthesis' in window) {
            window.speechSynthesis.getVoices();
        }
    }, []);

    // User Choices
    const [lang, setLang] = useState<"en-IN" | "ta-IN" | "hi-IN" | "te-IN">("en-IN");
    const [isListening, setIsListening] = useState(false);
    const recognitionRef = useRef<any>(null);

    // Dictionaries for Voice Prompts
    const PROMPTS = {
        LANG_SELECT: "Welcome to Procure Chain. For English, press 1. Tamil ku, press 2. Hindi ke liye, press 3. Telugu kosam, press 4.",
        "en-IN_MAIN_MENU": "Press 1 for Status. Press 2 for New Deposit. Press 3 for Wallet.",
        "ta-IN_MAIN_MENU": "நிலை 1. புதிய வைப்பு 2. வாலட் 3.",
        "hi-IN_MAIN_MENU": "स्थिति 1. जमा 2. वॉलेट 3.",
        "te-IN_MAIN_MENU": "స్థితికి 1. డిపాజిట్ 2. వాలెట్ 3.",
        "en-IN_DEPOSIT": "Please say the crop name and quantity in kilograms you wish to deposit.",
        "ta-IN_DEPOSIT": "பயிரின் பெயர் மற்றும் அளவை கிலோவில் கூறவும்.",
        "hi-IN_DEPOSIT": "फसल का नाम और वजन बताएं।",
        "te-IN_DEPOSIT": "పంట పేరు మరియు బరువు కిలోల్లో చెప్పండి.",
        "en-IN_STATUS": "Your status is Verified. Have a good day.",
        "ta-IN_STATUS": "உங்கள் நிலை சரிபார்க்கப்பட்டது.",
        "hi-IN_STATUS": "स्थिति सत्यापित है।",
        "te-IN_STATUS": "స్థితి ధృవీకరించబడింది."
    };

    // Simple mapping for Google Translate TTS dialects (Stripping -IN since it causes 404 errors)
    const getTTSLang = (code: string) => {
        if (code.includes('en')) return 'en-IN'; // en-IN is supported by Google
        if (code.includes('hi')) return 'hi';
        if (code.includes('ta')) return 'ta';
        if (code.includes('te')) return 'te';
        return 'en';
    };

    const speak = (text: string, langCode: string) => {
        try {
            const tl = getTTSLang(langCode);
            // Reverting to tw-ob API as gtx is rejecting Tamil (ta) and Telugu (te) with 404s
            const url = `https://translate.google.com/translate_tts?ie=UTF-8&tl=${tl}&client=tw-ob&q=${encodeURIComponent(text)}`;
            const audio = new Audio(url);

            audio.onplay = () => console.log("🗣️ Cloud Bot Speaking:", text, "Language:", tl);
            audio.onerror = (e) => console.log("Cloud TTS Error, using local OS voice for URL:", url, e);

            const playPromise = audio.play();
            if (playPromise !== undefined) {
                playPromise.catch(e => {
                    console.error("Cloud TTS blocked, falling back to local...", e);
                    // Fallback to local OS synthesis
                    if ('speechSynthesis' in window) {
                        window.speechSynthesis.cancel();
                        const utterance = new SpeechSynthesisUtterance(text);
                        (window as any).__speechUtterance = utterance;
                        // MUST use the requested language so the device doesn't just read numbers and ignore foreign letters
                        utterance.lang = langCode;
                        utterance.rate = 0.9;
                        window.speechSynthesis.speak(utterance);
                    }
                });
            }
        } catch (err) {
            console.error(err);
        }
    };

    const handleCallStart = () => {
        setCallStatus("ACTIVE");
        setIvrStep("LANG_SELECT");
        setScreenText(PROMPTS.LANG_SELECT);
        speak(PROMPTS.LANG_SELECT, "en-IN"); // Starts in english
    };

    const handleEndCall = () => {
        setCallStatus("IDLE");
        setIvrStep("LANG_SELECT");
        setScreenText("Call Ended.");
        setInput("");
        setIsListening(false);
        if ('speechSynthesis' in window) window.speechSynthesis.cancel();
        if (recognitionRef.current) recognitionRef.current.abort();
    };

    const handleKeyPress = (key: string) => {
        if (callStatus !== "ACTIVE") return;
        if (ivrStep === "DEPOSIT_VOICE" || ivrStep === "PROCESSING" || ivrStep === "END") return; // Keypad disabled during voice input

        window.speechSynthesis.cancel();
        setInput(key);
        setTimeout(() => setInput(""), 300); // Visual flash

        if (ivrStep === "LANG_SELECT") {
            let selectedLang = "en-IN";
            if (key === "2") selectedLang = "tamil-IN";
            if (key === "3") selectedLang = "hi-IN";
            if (key === "4") selectedLang = "te-IN";

            setLang(selectedLang as any);
            setIvrStep("MAIN_MENU");
            const prompt = PROMPTS[`${selectedLang}_MAIN_MENU` as keyof typeof PROMPTS] || PROMPTS["en-IN_MAIN_MENU"];
            setScreenText(prompt);
            speak(prompt, selectedLang);
        }
        else if (ivrStep === "MAIN_MENU") {
            if (key === "1") {
                const prompt = PROMPTS[`${lang}_STATUS` as keyof typeof PROMPTS] || PROMPTS["en-IN_STATUS"];
                setScreenText(prompt);
                speak(prompt, lang);
                setIvrStep("END");
                setTimeout(handleEndCall, 4000);
            }
            else if (key === "2") {
                setIvrStep("DEPOSIT_VOICE");
                const prompt = PROMPTS[`${lang}_DEPOSIT` as keyof typeof PROMPTS] || PROMPTS["en-IN_DEPOSIT"];
                setScreenText(prompt + "\n\n(Tap the Mic button to speak, or type a fallback phrase)");
                speak(prompt, lang);
            }
            else {
                speak("Invalid option", lang);
            }
        }
    };

    const startListening = () => {
        if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
            setScreenText("Speech Recognition not supported in this browser. Please use Chrome.");
            return;
        }

        const SpeechRec = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
        const recognition = new SpeechRec();
        recognitionRef.current = recognition;

        recognition.lang = lang;
        recognition.interimResults = false;
        recognition.maxAlternatives = 1;

        recognition.onstart = () => {
            setIsListening(true);
        };

        recognition.onresult = async (event: any) => {
            const transcript = event.results[0][0].transcript;
            setIsListening(false);
            setScreenText(`You said: "${transcript}"\nProcessing...`);
            await processVoiceCommand(transcript);
        };

        recognition.onerror = (event: any) => {
            const errName = event.error || (event.type === 'error' ? 'unknown_error' : event.type);
            console.error("Speech error:", event);
            setIsListening(false);
            setScreenText(`Mic Error: ${errName}\n\nPlease check permissions or try again.`);

            if (errName !== 'no-speech') {
                speak("Microphone error.", "en-IN");
            }
        };

        recognition.onend = () => {
            setIsListening(false);
        }

        recognition.start();
    };

    const processVoiceCommand = async (transcript: string) => {
        setIvrStep("PROCESSING");
        try {
            const res = await fetch("http://localhost:8001/ai_voice_command", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    text: transcript,
                    language: lang,
                    farmer_id: "FARMER_RK_001"
                })
            });

            const data = await res.json();

            if (data.success) {
                setScreenText(data.message);
                speak(data.message, lang);
            } else {
                setScreenText("Error: " + data.message);
                speak(data.message, lang);
            }

            setIvrStep("END");
            setTimeout(handleEndCall, 5000);

        } catch (e) {
            setScreenText("Network Error connecting to AI.");
            setIvrStep("END");
        }
    };

    return (
        <div className="min-h-screen bg-slate-200 flex items-center justify-center p-4">
            {/* PHONE BODY */}
            <div className="bg-slate-900 w-[300px] h-[600px] rounded-[40px] p-6 shadow-2xl relative border-8 border-slate-800 flex flex-col justify-between">

                {/* SCREEN */}
                <div className={`bg-[#e5ebe0] w-full h-[220px] rounded-lg p-4 font-mono text-slate-900 border-4 ${isListening ? 'border-red-500 shadow-[inset_0_0_20px_rgba(239,68,68,0.5)]' : 'border-slate-700 shadow-inner'} flex flex-col transition-all duration-300`}>
                    <div className="text-xs border-b border-slate-800/20 pb-1 mb-2 flex justify-between">
                        <span>📶 IVR System</span>
                        <span className={callStatus === "ACTIVE" ? "text-green-800 font-bold" : "text-slate-500"}>
                            {callStatus === "ACTIVE" ? "🟢 CALL ACTIVE" : "🔴 OFFLINE"}
                        </span>
                    </div>

                    <div className="whitespace-pre-wrap flex-1 overflow-y-auto text-sm font-bold leading-relaxed flex items-center justify-center text-center">
                        {screenText}
                    </div>

                    {ivrStep === "PROCESSING" && (
                        <div className="flex justify-center my-2">
                            <Loader2 className="animate-spin text-indigo-600" size={24} />
                        </div>
                    )}

                    {/* Visual Mic Indicator & Button */}
                    {ivrStep === "DEPOSIT_VOICE" && (
                        <div className="absolute top-[280px] left-1/2 -translate-x-1/2 flex flex-col items-center z-50 gap-2 w-full px-4">
                            <button
                                onClick={startListening}
                                disabled={isListening}
                                className={`w-full py-2 rounded-full text-white font-bold text-sm shadow-lg transition-all flex justify-center items-center gap-2 ${isListening ? 'bg-red-500 animate-pulse' : 'bg-indigo-600 hover:bg-indigo-500 active:scale-95'}`}
                            >
                                <Mic size={18} /> {isListening ? "LISTENING..." : "TAP TO SPEAK"}
                            </button>
                        </div>
                    )}

                    <div className="mt-2 border-t border-slate-800/20 pt-1 flex justify-between h-6">
                        <span className="text-lg font-bold tracking-widest">{input}</span>
                    </div>
                </div>

                {/* KEYPAD */}
                <div className="mt-4 grid grid-cols-3 gap-3 flex-1 content-center">
                    {['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#'].map((key) => (
                        <button
                            key={key}
                            onClick={() => handleKeyPress(key)}
                            disabled={callStatus !== "ACTIVE" || ivrStep === "DEPOSIT_VOICE" || ivrStep === "PROCESSING"}
                            className="bg-slate-700 hover:bg-slate-600 active:bg-slate-500 disabled:opacity-50 disabled:active:scale-100 text-white font-bold h-[45px] rounded-full shadow-lg transition-transform active:scale-95 text-xl"
                        >
                            {key}
                        </button>
                    ))}
                </div>

                {/* ACTION BUTTONS */}
                <div className="mt-4 flex justify-around px-2 items-end pb-2">
                    <button
                        onClick={handleEndCall}
                        className="bg-red-600 hover:bg-red-500 text-white w-[60px] h-[60px] rounded-full flex items-center justify-center shadow-lg active:scale-95 transition-all"
                    >
                        <PhoneOff size={24} fill="currentColor" />
                    </button>

                    <button
                        onClick={handleCallStart}
                        disabled={callStatus === "ACTIVE"}
                        className={`w-[60px] h-[60px] rounded-full flex items-center justify-center shadow-lg transition-all ${callStatus === "ACTIVE" ? 'bg-slate-700 text-slate-500 shadow-none' : 'bg-green-600 hover:bg-green-500 text-white active:scale-95'}`}
                    >
                        <Phone size={24} fill="currentColor" />
                    </button>
                </div>
            </div>

            {/* INSTRUCTION CARD */}
            <div className="absolute right-10 top-10 bg-white p-6 rounded-xl shadow-xl max-w-xs animate-in slide-in-from-right">
                <h3 className="font-bold text-lg mb-2 text-indigo-900">Multilingual IVR Beta</h3>
                <p className="text-sm text-slate-600 mb-4">
                    Experience an AI-powered voice call system.
                </p>
                <ol className="list-decimal pl-4 text-sm space-y-2 text-slate-700 font-medium border-b border-slate-100 pb-4 mb-4">
                    <li>Click the <b>Green Call Button</b>.</li>
                    <li>Wait for the Bot to speak menus.</li>
                    <li>Press <span className="bg-slate-200 px-1 rounded">1</span>, <span className="bg-slate-200 px-1 rounded">2</span>, <span className="bg-slate-200 px-1 rounded">3</span>... on the keypad to navigate.</li>
                    <li>When depositing, tap the <b>[TAP TO SPEAK]</b> button that appears and say: <br /><i className="text-indigo-600">"100 kg Rice"</i></li>
                </ol>

                {/* Fallback for Mic Issues */}
                <div className="bg-slate-50 p-3 rounded-lg border border-slate-200">
                    <h4 className="text-xs font-bold text-slate-800 mb-2">Microphone Fallback</h4>
                    <p className="text-[10px] text-slate-500 mb-2">If your browser blocks the mic, type your phrase here to simulate a successful voice capture:</p>
                    <div className="flex gap-2">
                        <input id="fallbackInput" type="text" placeholder="e.g. 50kg rice" className="w-full text-xs px-2 py-1 border rounded" />
                        <button
                            onClick={async () => {
                                const val = (document.getElementById('fallbackInput') as HTMLInputElement).value;
                                if (val) await processVoiceCommand(val);
                            }}
                            className="bg-slate-800 text-white text-[10px] px-2 py-1 rounded font-bold hover:bg-slate-700"
                        >
                            Send
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
}
