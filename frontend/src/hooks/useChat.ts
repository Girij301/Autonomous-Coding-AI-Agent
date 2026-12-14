import { useState } from "react";

import type { ChatMessage } from "@/services/chat";

import { PlannerService } from "@/services/planner";
import type { ClarificationQuestion } from "@/services/planner";
import { ChatService } from "@/services/chat";

export function useChat(
  sessionId: string,
  onPlanReady: (enrichedTask: string) => void,
) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState<boolean>(false);

  const [pendingQuestions, setPendingQuestions] = useState<
    ClarificationQuestion[]
  >([]);
  const [activeQuestionIndex, setActiveQuestionIndex] = useState<number>(0);
  const [originalTask, setOriginalTask] = useState<string>("");
  const [collectedAnswers, setCollectedAnswers] = useState<
    Record<string, string>
  >({});

  function pushAssistantQuestion(question: ClarificationQuestion) {
    setMessages((previous) => [
      ...previous,
      {
        role: "assistant",
        content: question.question,
        activeQuestion: question,
      },
    ]);
  }

  async function runIntentCheck(
    task: string,
    answers?: Record<string, string>,
  ) {
    const response = await PlannerService.checkIntent({
      session_id: sessionId,
      task,
      answers,
    });

    if (response.data.status === "needs_clarification") {
      const questions = response.data.questions;

      setPendingQuestions(questions);
      setActiveQuestionIndex(0);

      if (questions.length > 0) {
        pushAssistantQuestion(questions[0]);
      }

      return;
    }

    setPendingQuestions([]);
    setActiveQuestionIndex(0);

    setMessages((previous) => [
      ...previous,
      {
        role: "assistant",
        content: "Got it — generating the execution plan now.",
      },
    ]);

    onPlanReady(response.data.enriched_task ?? task);
  }

  async function hydrate() {
    try {
      const history = await ChatService.getHistory(sessionId);

      setMessages(
        history.map((m) => ({
          role: m.role,
          content: m.content,
        })),
      );
    } catch (error) {
      console.error("Failed to load chat history:", error);
    }
  }

  async function sendMessage(content: string) {
    const value = content.trim();

    if (!value) return;

    setMessages((previous) => [
      ...previous,
      { role: "user", content: value },
    ]);

    if (pendingQuestions.length > 0) {
      const question = pendingQuestions[activeQuestionIndex];

      const nextAnswers = {
        ...collectedAnswers,
        [question.id]: value,
      };

      setCollectedAnswers(nextAnswers);

      const nextIndex = activeQuestionIndex + 1;

      if (nextIndex < pendingQuestions.length) {
        setActiveQuestionIndex(nextIndex);
        pushAssistantQuestion(pendingQuestions[nextIndex]);
        return;
      }

      setLoading(true);

      try {
        await runIntentCheck(originalTask, nextAnswers);
      } catch (error) {
        console.error("Intent Check Error:", error);

        setMessages((previous) => [
          ...previous,
          {
            role: "assistant",
            content:
              "Something went wrong while checking your requirements.",
          },
        ]);
      } finally {
        setLoading(false);
      }

      return;
    }

    setOriginalTask(value);
    setCollectedAnswers({});

    setLoading(true);

    try {
      await runIntentCheck(value);
    } catch (error) {
      console.error("Intent Check Error:", error);

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content:
            "Something went wrong while checking your requirements.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function answerActiveQuestion(answer: string) {
    return sendMessage(answer);
  }

  return {
    messages,
    loading,
    sendMessage,
    answerActiveQuestion,
    hydrate,
  };
}
