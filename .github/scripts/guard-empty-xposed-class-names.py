
diff --git a/src/app.js b/src/app.js
index 0000000..0000000 100644
--- a/src/app.js
+++ b/src/app.js
@@ -120,9 +120,13 @@ const dns = (host) =>
 	config.forceHost
 		? Promise.resolve([config.forceHost])
-		: new Promise((resolve, reject) =>
+		: new Promise((resolve) =>
 				require('dns').lookup(host, { all: true }, (error, records) =>
 					error
-						? reject(error)
+						? (logger.warn(
+								{ err: error, host },
+								'DNS lookup failed at startup; using request-time DNS'
+							),
+							resolve([]))
 						: resolve(records.map((record) => record.address))
 				)
 			);
