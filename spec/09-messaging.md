# Messaging and translation

A single person can have a phone and another authorized device. Each messaging device has its own credential. The identity service authenticates the binding. A delivery service transports key packages, commits and messages. The private messaging class uses [MLS](https://www.rfc-editor.org/rfc/rfc9420.html) for direct and group communications.

**STY-CHAT-001** A client MUST verify the identity, device key binding and applicable room policy before adding a device. A private conversation MUST use the actual group roster and committed MLS epoch. The signature suite for a SealLink record does not establish which cipher suite protects a conversation.

**STY-CHAT-002** On a confirmed device removal, the client MUST reconcile both the device authorization and the relevant group changes. Suspend new sensitive sends to an affected group pending the committed removal. A returning device MUST process missing commits or rejoin through an authorized current member.

**STY-CHAT-003** Private attachments MUST be encrypted before external storage. Send their retrieval key inside the protected conversation. Push messages SHOULD carry a wake-up hint only. A user may opt into a local preview rendered by the recipient's own device. Notification and translation caches MUST retain the account and audience boundary.

**STY-CHAT-004** A client MUST keep the signed original available next to a translated rendering. For private text prefer on-device translation. Sending selected text to an external translator or model requires explicit authorization for that disclosure. If unavailable, retain the original and explain the missing language pair.

**STY-CHAT-005** Importing a public channel or publishing a digest MUST honor the source's distribution permissions and audience. An authorized reader of a restricted group does not automatically have permission to republish its contents. An extracted meeting proposal requires organizer confirmation before it becomes a community event.
