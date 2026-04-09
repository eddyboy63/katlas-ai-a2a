/**
 * Travel Demo Component Exports
 * 
 * This barrel file exports all sub-components used by the Travel Demo.
 */

// Shared UI components
export {
  ProvenanceBadge,
  SharingBadge,
  WalletCredentialCard,
  ActorAccessCard,
  ReceiptPackEntry,
  getMessageBubbleStyle,
  MessageBubble,
  DisruptionBanner
} from './shared';

// Baggage components
export {
  CriticalityBadge,
  BaggageStatusBadge,
  BaggageItemCard,
  CustodyChainView,
  BaggageActorCard,
  BaggageReceiptEntry,
  BaggageDelayBanner,
  BaggageMessageBubble,
  BaggageReceiptModal,
  ShareEvidencePackModal
} from './baggage';

// Modal components
export {
  ReceiptPackModal
} from './modals';

// Journey components
export {
  JourneyProgress
} from './journey';
