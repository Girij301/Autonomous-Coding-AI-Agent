import { useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { Workspace } from "@/components/workspace";

export function WorkspacePage() {
  const { sessionId } = useParams<{ sessionId?: string }>();
  const navigate = useNavigate();

  useEffect(() => {
    if (!sessionId) {
      const newId = crypto.randomUUID();
      navigate(`/workspace/${newId}`, { replace: true });
    }
  }, [sessionId, navigate]);

  if (!sessionId) {
    return null;
  }

  return <Workspace executionId={sessionId} />;
}