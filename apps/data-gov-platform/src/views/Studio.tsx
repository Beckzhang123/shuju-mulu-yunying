// Studio.tsx — 任务中心 v5.0 FlowDraw（ProcessOn能力复刻薄壳）
// 推翻令②：AI共创/编排体系全部退场，任务中心=专业流程图绘制器（形状库×画布×属性面板）
import FlowDraw from './FlowDraw';

export default function Studio({ workspaceId }: { workspaceId?: string }) {
  return <FlowDraw workspaceId={workspaceId} />;
}
