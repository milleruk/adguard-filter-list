/* QRCode for JavaScript — Copyright (c) 2009 Kazuhiko Arase.
MIT License
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:
The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
Source: qrcode-terminal 0.12.0, vendor/QRCode (Node adaptation, bundled here
with a static module loader). https://github.com/gtanner/qrcode-terminal


                                 Apache License
                           Version 2.0, January 2004
                        http://www.apache.org/licenses/

   TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION

   1. Definitions.

      "License" shall mean the terms and conditions for use, reproduction,
      and distribution as defined by Sections 1 through 9 of this document.

      "Licensor" shall mean the copyright owner or entity authorized by
      the copyright owner that is granting the License.

      "Legal Entity" shall mean the union of the acting entity and all
      other entities that control, are controlled by, or are under common
      control with that entity. For the purposes of this definition,
      "control" means (i) the power, direct or indirect, to cause the
      direction or management of such entity, whether by contract or
      otherwise, or (ii) ownership of fifty percent (50%) or more of the
      outstanding shares, or (iii) beneficial ownership of such entity.

      "You" (or "Your") shall mean an individual or Legal Entity
      exercising permissions granted by this License.

      "Source" form shall mean the preferred form for making modifications,
      including but not limited to software source code, documentation
      source, and configuration files.

      "Object" form shall mean any form resulting from mechanical
      transformation or translation of a Source form, including but
      not limited to compiled object code, generated documentation,
      and conversions to other media types.

      "Work" shall mean the work of authorship, whether in Source or
      Object form, made available under the License, as indicated by a
      copyright notice that is included in or attached to the work
      (an example is provided in the Appendix below).

      "Derivative Works" shall mean any work, whether in Source or Object
      form, that is based on (or derived from) the Work and for which the
      editorial revisions, annotations, elaborations, or other modifications
      represent, as a whole, an original work of authorship. For the purposes
      of this License, Derivative Works shall not include works that remain
      separable from, or merely link (or bind by name) to the interfaces of,
      the Work and Derivative Works thereof.

      "Contribution" shall mean any work of authorship, including
      the original version of the Work and any modifications or additions
      to that Work or Derivative Works thereof, that is intentionally
      submitted to Licensor for inclusion in the Work by the copyright owner
      or by an individual or Legal Entity authorized to submit on behalf of
      the copyright owner. For the purposes of this definition, "submitted"
      means any form of electronic, verbal, or written communication sent
      to the Licensor or its representatives, including but not limited to
      communication on electronic mailing lists, source code control systems,
      and issue tracking systems that are managed by, or on behalf of, the
      Licensor for the purpose of discussing and improving the Work, but
      excluding communication that is conspicuously marked or otherwise
      designated in writing by the copyright owner as "Not a Contribution."

      "Contributor" shall mean Licensor and any individual or Legal Entity
      on behalf of whom a Contribution has been received by Licensor and
      subsequently incorporated within the Work.

   2. Grant of Copyright License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      copyright license to reproduce, prepare Derivative Works of,
      publicly display, publicly perform, sublicense, and distribute the
      Work and such Derivative Works in Source or Object form.

   3. Grant of Patent License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      (except as stated in this section) patent license to make, have made,
      use, offer to sell, sell, import, and otherwise transfer the Work,
      where such license applies only to those patent claims licensable
      by such Contributor that are necessarily infringed by their
      Contribution(s) alone or by combination of their Contribution(s)
      with the Work to which such Contribution(s) was submitted. If You
      institute patent litigation against any entity (including a
      cross-claim or counterclaim in a lawsuit) alleging that the Work
      or a Contribution incorporated within the Work constitutes direct
      or contributory patent infringement, then any patent licenses
      granted to You under this License for that Work shall terminate
      as of the date such litigation is filed.

   4. Redistribution. You may reproduce and distribute copies of the
      Work or Derivative Works thereof in any medium, with or without
      modifications, and in Source or Object form, provided that You
      meet the following conditions:

      (a) You must give any other recipients of the Work or
          Derivative Works a copy of this License; and

      (b) You must cause any modified files to carry prominent notices
          stating that You changed the files; and

      (c) You must retain, in the Source form of any Derivative Works
          that You distribute, all copyright, patent, trademark, and
          attribution notices from the Source form of the Work,
          excluding those notices that do not pertain to any part of
          the Derivative Works; and

      (d) If the Work includes a "NOTICE" text file as part of its
          distribution, then any Derivative Works that You distribute must
          include a readable copy of the attribution notices contained
          within such NOTICE file, excluding those notices that do not
          pertain to any part of the Derivative Works, in at least one
          of the following places: within a NOTICE text file distributed
          as part of the Derivative Works; within the Source form or
          documentation, if provided along with the Derivative Works; or,
          within a display generated by the Derivative Works, if and
          wherever such third-party notices normally appear. The contents
          of the NOTICE file are for informational purposes only and
          do not modify the License. You may add Your own attribution
          notices within Derivative Works that You distribute, alongside
          or as an addendum to the NOTICE text from the Work, provided
          that such additional attribution notices cannot be construed
          as modifying the License.

      You may add Your own copyright statement to Your modifications and
      may provide additional or different license terms and conditions
      for use, reproduction, or distribution of Your modifications, or
      for any such Derivative Works as a whole, provided Your use,
      reproduction, and distribution of the Work otherwise complies with
      the conditions stated in this License.

   5. Submission of Contributions. Unless You explicitly state otherwise,
      any Contribution intentionally submitted for inclusion in the Work
      by You to the Licensor shall be under the terms and conditions of
      this License, without any additional terms or conditions.
      Notwithstanding the above, nothing herein shall supersede or modify
      the terms of any separate license agreement you may have executed
      with Licensor regarding such Contributions.

   6. Trademarks. This License does not grant permission to use the trade
      names, trademarks, service marks, or product names of the Licensor,
      except as required for reasonable and customary use in describing the
      origin of the Work and reproducing the content of the NOTICE file.

   7. Disclaimer of Warranty. Unless required by applicable law or
      agreed to in writing, Licensor provides the Work (and each
      Contributor provides its Contributions) on an "AS IS" BASIS,
      WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or
      implied, including, without limitation, any warranties or conditions
      of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A
      PARTICULAR PURPOSE. You are solely responsible for determining the
      appropriateness of using or redistributing the Work and assume any
      risks associated with Your exercise of permissions under this License.

   8. Limitation of Liability. In no event and under no legal theory,
      whether in tort (including negligence), contract, or otherwise,
      unless required by applicable law (such as deliberate and grossly
      negligent acts) or agreed to in writing, shall any Contributor be
      liable to You for damages, including any direct, indirect, special,
      incidental, or consequential damages of any character arising as a
      result of this License or out of the use or inability to use the
      Work (including but not limited to damages for loss of goodwill,
      work stoppage, computer failure or malfunction, or any and all
      other commercial damages or losses), even if such Contributor
      has been advised of the possibility of such damages.

   9. Accepting Warranty or Additional Liability. While redistributing
      the Work or Derivative Works thereof, You may choose to offer,
      and charge a fee for, acceptance of support, warranty, indemnity,
      or other liability obligations and/or rights consistent with this
      License. However, in accepting such obligations, You may act only
      on Your own behalf and on Your sole responsibility, not on behalf
      of any other Contributor, and only if You agree to indemnify,
      defend, and hold each Contributor harmless for any liability
      incurred by, or claims asserted against, such Contributor by reason
      of your accepting any such warranty or additional liability.

   END OF TERMS AND CONDITIONS

   APPENDIX: How to apply the Apache License to your work.

      To apply the Apache License to your work, attach the following
      boilerplate notice, with the fields enclosed by brackets "[]"
      replaced with your own identifying information. (Don't include
      the brackets!)  The text should be enclosed in the appropriate
      comment syntax for the file format. We also recommend that a
      file or class name and description of purpose be included on the
      same "printed page" as the copyright notice for easier
      identification within third-party archives.

   Copyright [yyyy] [name of copyright owner]

   Licensed under the Apache License, Version 2.0 (the "License");
   you may not use this file except in compliance with the License.
   You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License.

==============================================================
This product also include the following software:
==============================================================

 QRCode for JavaScript

 Copyright (c) 2009 Kazuhiko Arase

 URL: http://www.d-project.com/

 Licensed under the MIT license:
   http://www.opensource.org/licenses/mit-license.php

 The word "QR Code" is registered trademark of 
 DENSO WAVE INCORPORATED
   http://www.denso-wave.com/qrcode/faqpatent-e.html

Located in ./vendor/QRCode
- project has been modified to work in Node and some refactoring was done for code cleanup

*/
// Local QR generation; no network service or remote script.
const MillerQR = (() => {
  const modules = {
'./QR8bitByte': function(module, exports, require) {
var QRMode = require('./QRMode');

function QR8bitByte(data) {
	this.mode = QRMode.MODE_8BIT_BYTE;
	this.data = data;
}

QR8bitByte.prototype = {

	getLength : function() {
		return this.data.length;
	},
	
	write : function(buffer) {
		for (var i = 0; i < this.data.length; i++) {
			// not JIS ...
			buffer.put(this.data.charCodeAt(i), 8);
		}
	}
};

module.exports = QR8bitByte;

},
'./QRBitBuffer': function(module, exports, require) {
function QRBitBuffer() {
	this.buffer = [];
	this.length = 0;
}

QRBitBuffer.prototype = {

	get : function(index) {
		var bufIndex = Math.floor(index / 8);
		return ( (this.buffer[bufIndex] >>> (7 - index % 8) ) & 1) == 1;
	},
	
	put : function(num, length) {
		for (var i = 0; i < length; i++) {
			this.putBit( ( (num >>> (length - i - 1) ) & 1) == 1);
		}
	},
	
	getLengthInBits : function() {
		return this.length;
	},
	
	putBit : function(bit) {
	
		var bufIndex = Math.floor(this.length / 8);
		if (this.buffer.length <= bufIndex) {
			this.buffer.push(0);
		}
	
		if (bit) {
			this.buffer[bufIndex] |= (0x80 >>> (this.length % 8) );
		}
	
		this.length++;
	}
};

module.exports = QRBitBuffer;

},
'./QRErrorCorrectLevel': function(module, exports, require) {
module.exports = {
	L : 1,
	M : 0,
	Q : 3,
	H : 2
};


},
'./QRMaskPattern': function(module, exports, require) {
module.exports = {
	PATTERN000 : 0,
	PATTERN001 : 1,
	PATTERN010 : 2,
	PATTERN011 : 3,
	PATTERN100 : 4,
	PATTERN101 : 5,
	PATTERN110 : 6,
	PATTERN111 : 7
};

},
'./QRMath': function(module, exports, require) {
var QRMath = {

	glog : function(n) {
	
		if (n < 1) {
			throw new Error("glog(" + n + ")");
		}
		
		return QRMath.LOG_TABLE[n];
	},
	
	gexp : function(n) {
	
		while (n < 0) {
			n += 255;
		}
	
		while (n >= 256) {
			n -= 255;
		}
	
		return QRMath.EXP_TABLE[n];
	},
	
	EXP_TABLE : new Array(256),
	
	LOG_TABLE : new Array(256)

};
	
for (var i = 0; i < 8; i++) {
	QRMath.EXP_TABLE[i] = 1 << i;
}
for (var i = 8; i < 256; i++) {
	QRMath.EXP_TABLE[i] = QRMath.EXP_TABLE[i - 4]
		^ QRMath.EXP_TABLE[i - 5]
		^ QRMath.EXP_TABLE[i - 6]
		^ QRMath.EXP_TABLE[i - 8];
}
for (var i = 0; i < 255; i++) {
	QRMath.LOG_TABLE[QRMath.EXP_TABLE[i] ] = i;
}

module.exports = QRMath;

},
'./QRMode': function(module, exports, require) {
module.exports = {
    MODE_NUMBER :       1 << 0,
    MODE_ALPHA_NUM :    1 << 1,
    MODE_8BIT_BYTE :    1 << 2,
    MODE_KANJI :        1 << 3
};

},
'./QRPolynomial': function(module, exports, require) {
var QRMath = require('./QRMath');

function QRPolynomial(num, shift) {
	if (num.length === undefined) {
		throw new Error(num.length + "/" + shift);
	}

	var offset = 0;

	while (offset < num.length && num[offset] === 0) {
		offset++;
	}

	this.num = new Array(num.length - offset + shift);
	for (var i = 0; i < num.length - offset; i++) {
		this.num[i] = num[i + offset];
	}
}

QRPolynomial.prototype = {

	get : function(index) {
		return this.num[index];
	},
	
	getLength : function() {
		return this.num.length;
	},
	
	multiply : function(e) {
	
		var num = new Array(this.getLength() + e.getLength() - 1);
	
		for (var i = 0; i < this.getLength(); i++) {
			for (var j = 0; j < e.getLength(); j++) {
				num[i + j] ^= QRMath.gexp(QRMath.glog(this.get(i) ) + QRMath.glog(e.get(j) ) );
			}
		}
	
		return new QRPolynomial(num, 0);
	},
	
	mod : function(e) {
	
		if (this.getLength() - e.getLength() < 0) {
			return this;
		}
	
		var ratio = QRMath.glog(this.get(0) ) - QRMath.glog(e.get(0) );
	
		var num = new Array(this.getLength() );
		
		for (var i = 0; i < this.getLength(); i++) {
			num[i] = this.get(i);
		}
		
		for (var x = 0; x < e.getLength(); x++) {
			num[x] ^= QRMath.gexp(QRMath.glog(e.get(x) ) + ratio);
		}
	
		// recursive call
		return new QRPolynomial(num, 0).mod(e);
	}
};

module.exports = QRPolynomial;

},
'./QRRSBlock': function(module, exports, require) {
var QRErrorCorrectLevel = require('./QRErrorCorrectLevel');

function QRRSBlock(totalCount, dataCount) {
	this.totalCount = totalCount;
	this.dataCount  = dataCount;
}

QRRSBlock.RS_BLOCK_TABLE = [

	// L
	// M
	// Q
	// H

	// 1
	[1, 26, 19],
	[1, 26, 16],
	[1, 26, 13],
	[1, 26, 9],
	
	// 2
	[1, 44, 34],
	[1, 44, 28],
	[1, 44, 22],
	[1, 44, 16],

	// 3
	[1, 70, 55],
	[1, 70, 44],
	[2, 35, 17],
	[2, 35, 13],

	// 4		
	[1, 100, 80],
	[2, 50, 32],
	[2, 50, 24],
	[4, 25, 9],
	
	// 5
	[1, 134, 108],
	[2, 67, 43],
	[2, 33, 15, 2, 34, 16],
	[2, 33, 11, 2, 34, 12],
	
	// 6
	[2, 86, 68],
	[4, 43, 27],
	[4, 43, 19],
	[4, 43, 15],
	
	// 7		
	[2, 98, 78],
	[4, 49, 31],
	[2, 32, 14, 4, 33, 15],
	[4, 39, 13, 1, 40, 14],
	
	// 8
	[2, 121, 97],
	[2, 60, 38, 2, 61, 39],
	[4, 40, 18, 2, 41, 19],
	[4, 40, 14, 2, 41, 15],
	
	// 9
	[2, 146, 116],
	[3, 58, 36, 2, 59, 37],
	[4, 36, 16, 4, 37, 17],
	[4, 36, 12, 4, 37, 13],
	
	// 10		
	[2, 86, 68, 2, 87, 69],
	[4, 69, 43, 1, 70, 44],
	[6, 43, 19, 2, 44, 20],
	[6, 43, 15, 2, 44, 16],

	// 11
	[4, 101, 81],
	[1, 80, 50, 4, 81, 51],
	[4, 50, 22, 4, 51, 23],
	[3, 36, 12, 8, 37, 13],

	// 12
	[2, 116, 92, 2, 117, 93],
	[6, 58, 36, 2, 59, 37],
	[4, 46, 20, 6, 47, 21],
	[7, 42, 14, 4, 43, 15],

	// 13
	[4, 133, 107],
	[8, 59, 37, 1, 60, 38],
	[8, 44, 20, 4, 45, 21],
	[12, 33, 11, 4, 34, 12],

	// 14
	[3, 145, 115, 1, 146, 116],
	[4, 64, 40, 5, 65, 41],
	[11, 36, 16, 5, 37, 17],
	[11, 36, 12, 5, 37, 13],

	// 15
	[5, 109, 87, 1, 110, 88],
	[5, 65, 41, 5, 66, 42],
	[5, 54, 24, 7, 55, 25],
	[11, 36, 12],

	// 16
	[5, 122, 98, 1, 123, 99],
	[7, 73, 45, 3, 74, 46],
	[15, 43, 19, 2, 44, 20],
	[3, 45, 15, 13, 46, 16],

	// 17
	[1, 135, 107, 5, 136, 108],
	[10, 74, 46, 1, 75, 47],
	[1, 50, 22, 15, 51, 23],
	[2, 42, 14, 17, 43, 15],

	// 18
	[5, 150, 120, 1, 151, 121],
	[9, 69, 43, 4, 70, 44],
	[17, 50, 22, 1, 51, 23],
	[2, 42, 14, 19, 43, 15],

	// 19
	[3, 141, 113, 4, 142, 114],
	[3, 70, 44, 11, 71, 45],
	[17, 47, 21, 4, 48, 22],
	[9, 39, 13, 16, 40, 14],

	// 20
	[3, 135, 107, 5, 136, 108],
	[3, 67, 41, 13, 68, 42],
	[15, 54, 24, 5, 55, 25],
	[15, 43, 15, 10, 44, 16],

	// 21
	[4, 144, 116, 4, 145, 117],
	[17, 68, 42],
	[17, 50, 22, 6, 51, 23],
	[19, 46, 16, 6, 47, 17],

	// 22
	[2, 139, 111, 7, 140, 112],
	[17, 74, 46],
	[7, 54, 24, 16, 55, 25],
	[34, 37, 13],

	// 23
	[4, 151, 121, 5, 152, 122],
	[4, 75, 47, 14, 76, 48],
	[11, 54, 24, 14, 55, 25],
	[16, 45, 15, 14, 46, 16],

	// 24
	[6, 147, 117, 4, 148, 118],
	[6, 73, 45, 14, 74, 46],
	[11, 54, 24, 16, 55, 25],
	[30, 46, 16, 2, 47, 17],

	// 25
	[8, 132, 106, 4, 133, 107],
	[8, 75, 47, 13, 76, 48],
	[7, 54, 24, 22, 55, 25],
	[22, 45, 15, 13, 46, 16],

	// 26
	[10, 142, 114, 2, 143, 115],
	[19, 74, 46, 4, 75, 47],
	[28, 50, 22, 6, 51, 23],
	[33, 46, 16, 4, 47, 17],

	// 27
	[8, 152, 122, 4, 153, 123],
	[22, 73, 45, 3, 74, 46],
	[8, 53, 23, 26, 54, 24],
	[12, 45, 15, 28, 46, 16],

	// 28
	[3, 147, 117, 10, 148, 118],
	[3, 73, 45, 23, 74, 46],
	[4, 54, 24, 31, 55, 25],
	[11, 45, 15, 31, 46, 16],

	// 29
	[7, 146, 116, 7, 147, 117],
	[21, 73, 45, 7, 74, 46],
	[1, 53, 23, 37, 54, 24],
	[19, 45, 15, 26, 46, 16],

	// 30
	[5, 145, 115, 10, 146, 116],
	[19, 75, 47, 10, 76, 48],
	[15, 54, 24, 25, 55, 25],
	[23, 45, 15, 25, 46, 16],

	// 31
	[13, 145, 115, 3, 146, 116],
	[2, 74, 46, 29, 75, 47],
	[42, 54, 24, 1, 55, 25],
	[23, 45, 15, 28, 46, 16],

	// 32
	[17, 145, 115],
	[10, 74, 46, 23, 75, 47],
	[10, 54, 24, 35, 55, 25],
	[19, 45, 15, 35, 46, 16],

	// 33
	[17, 145, 115, 1, 146, 116],
	[14, 74, 46, 21, 75, 47],
	[29, 54, 24, 19, 55, 25],
	[11, 45, 15, 46, 46, 16],

	// 34
	[13, 145, 115, 6, 146, 116],
	[14, 74, 46, 23, 75, 47],
	[44, 54, 24, 7, 55, 25],
	[59, 46, 16, 1, 47, 17],

	// 35
	[12, 151, 121, 7, 152, 122],
	[12, 75, 47, 26, 76, 48],
	[39, 54, 24, 14, 55, 25],
	[22, 45, 15, 41, 46, 16],

	// 36
	[6, 151, 121, 14, 152, 122],
	[6, 75, 47, 34, 76, 48],
	[46, 54, 24, 10, 55, 25],
	[2, 45, 15, 64, 46, 16],

	// 37
	[17, 152, 122, 4, 153, 123],
	[29, 74, 46, 14, 75, 47],
	[49, 54, 24, 10, 55, 25],
	[24, 45, 15, 46, 46, 16],

	// 38
	[4, 152, 122, 18, 153, 123],
	[13, 74, 46, 32, 75, 47],
	[48, 54, 24, 14, 55, 25],
	[42, 45, 15, 32, 46, 16],

	// 39
	[20, 147, 117, 4, 148, 118],
	[40, 75, 47, 7, 76, 48],
	[43, 54, 24, 22, 55, 25],
	[10, 45, 15, 67, 46, 16],

	// 40
	[19, 148, 118, 6, 149, 119],
	[18, 75, 47, 31, 76, 48],
	[34, 54, 24, 34, 55, 25],
	[20, 45, 15, 61, 46, 16]
];

QRRSBlock.getRSBlocks = function(typeNumber, errorCorrectLevel) {
	
	var rsBlock = QRRSBlock.getRsBlockTable(typeNumber, errorCorrectLevel);
	
	if (rsBlock === undefined) {
		throw new Error("bad rs block @ typeNumber:" + typeNumber + "/errorCorrectLevel:" + errorCorrectLevel);
	}

	var length = rsBlock.length / 3;
	
	var list = [];
	
	for (var i = 0; i < length; i++) {

		var count = rsBlock[i * 3 + 0];
		var totalCount = rsBlock[i * 3 + 1];
		var dataCount  = rsBlock[i * 3 + 2];

		for (var j = 0; j < count; j++) {
			list.push(new QRRSBlock(totalCount, dataCount) );	
		}
	}
	
	return list;
};

QRRSBlock.getRsBlockTable = function(typeNumber, errorCorrectLevel) {

	switch(errorCorrectLevel) {
	case QRErrorCorrectLevel.L :
		return QRRSBlock.RS_BLOCK_TABLE[(typeNumber - 1) * 4 + 0];
	case QRErrorCorrectLevel.M :
		return QRRSBlock.RS_BLOCK_TABLE[(typeNumber - 1) * 4 + 1];
	case QRErrorCorrectLevel.Q :
		return QRRSBlock.RS_BLOCK_TABLE[(typeNumber - 1) * 4 + 2];
	case QRErrorCorrectLevel.H :
		return QRRSBlock.RS_BLOCK_TABLE[(typeNumber - 1) * 4 + 3];
	default :
		return undefined;
	}
};

module.exports = QRRSBlock;

},
'./QRUtil': function(module, exports, require) {
var QRMode = require('./QRMode');
var QRPolynomial = require('./QRPolynomial');
var QRMath = require('./QRMath');
var QRMaskPattern = require('./QRMaskPattern');

var QRUtil = {

    PATTERN_POSITION_TABLE : [
        [],
        [6, 18],
        [6, 22],
        [6, 26],
        [6, 30],
        [6, 34],
        [6, 22, 38],
        [6, 24, 42],
        [6, 26, 46],
        [6, 28, 50],
        [6, 30, 54],        
        [6, 32, 58],
        [6, 34, 62],
        [6, 26, 46, 66],
        [6, 26, 48, 70],
        [6, 26, 50, 74],
        [6, 30, 54, 78],
        [6, 30, 56, 82],
        [6, 30, 58, 86],
        [6, 34, 62, 90],
        [6, 28, 50, 72, 94],
        [6, 26, 50, 74, 98],
        [6, 30, 54, 78, 102],
        [6, 28, 54, 80, 106],
        [6, 32, 58, 84, 110],
        [6, 30, 58, 86, 114],
        [6, 34, 62, 90, 118],
        [6, 26, 50, 74, 98, 122],
        [6, 30, 54, 78, 102, 126],
        [6, 26, 52, 78, 104, 130],
        [6, 30, 56, 82, 108, 134],
        [6, 34, 60, 86, 112, 138],
        [6, 30, 58, 86, 114, 142],
        [6, 34, 62, 90, 118, 146],
        [6, 30, 54, 78, 102, 126, 150],
        [6, 24, 50, 76, 102, 128, 154],
        [6, 28, 54, 80, 106, 132, 158],
        [6, 32, 58, 84, 110, 136, 162],
        [6, 26, 54, 82, 110, 138, 166],
        [6, 30, 58, 86, 114, 142, 170]
    ],

    G15 : (1 << 10) | (1 << 8) | (1 << 5) | (1 << 4) | (1 << 2) | (1 << 1) | (1 << 0),
    G18 : (1 << 12) | (1 << 11) | (1 << 10) | (1 << 9) | (1 << 8) | (1 << 5) | (1 << 2) | (1 << 0),
    G15_MASK : (1 << 14) | (1 << 12) | (1 << 10)    | (1 << 4) | (1 << 1),

    getBCHTypeInfo : function(data) {
        var d = data << 10;
        while (QRUtil.getBCHDigit(d) - QRUtil.getBCHDigit(QRUtil.G15) >= 0) {
            d ^= (QRUtil.G15 << (QRUtil.getBCHDigit(d) - QRUtil.getBCHDigit(QRUtil.G15) ) );    
        }
        return ( (data << 10) | d) ^ QRUtil.G15_MASK;
    },

    getBCHTypeNumber : function(data) {
        var d = data << 12;
        while (QRUtil.getBCHDigit(d) - QRUtil.getBCHDigit(QRUtil.G18) >= 0) {
            d ^= (QRUtil.G18 << (QRUtil.getBCHDigit(d) - QRUtil.getBCHDigit(QRUtil.G18) ) );    
        }
        return (data << 12) | d;
    },

    getBCHDigit : function(data) {

        var digit = 0;

        while (data !== 0) {
            digit++;
            data >>>= 1;
        }

        return digit;
    },

    getPatternPosition : function(typeNumber) {
        return QRUtil.PATTERN_POSITION_TABLE[typeNumber - 1];
    },

    getMask : function(maskPattern, i, j) {
        
        switch (maskPattern) {
            
        case QRMaskPattern.PATTERN000 : return (i + j) % 2 === 0;
        case QRMaskPattern.PATTERN001 : return i % 2 === 0;
        case QRMaskPattern.PATTERN010 : return j % 3 === 0;
        case QRMaskPattern.PATTERN011 : return (i + j) % 3 === 0;
        case QRMaskPattern.PATTERN100 : return (Math.floor(i / 2) + Math.floor(j / 3) ) % 2 === 0;
        case QRMaskPattern.PATTERN101 : return (i * j) % 2 + (i * j) % 3 === 0;
        case QRMaskPattern.PATTERN110 : return ( (i * j) % 2 + (i * j) % 3) % 2 === 0;
        case QRMaskPattern.PATTERN111 : return ( (i * j) % 3 + (i + j) % 2) % 2 === 0;

        default :
            throw new Error("bad maskPattern:" + maskPattern);
        }
    },

    getErrorCorrectPolynomial : function(errorCorrectLength) {

        var a = new QRPolynomial([1], 0);

        for (var i = 0; i < errorCorrectLength; i++) {
            a = a.multiply(new QRPolynomial([1, QRMath.gexp(i)], 0) );
        }

        return a;
    },

    getLengthInBits : function(mode, type) {

        if (1 <= type && type < 10) {

            // 1 - 9

            switch(mode) {
            case QRMode.MODE_NUMBER     : return 10;
            case QRMode.MODE_ALPHA_NUM  : return 9;
            case QRMode.MODE_8BIT_BYTE  : return 8;
            case QRMode.MODE_KANJI      : return 8;
            default :
                throw new Error("mode:" + mode);
            }

        } else if (type < 27) {

            // 10 - 26

            switch(mode) {
            case QRMode.MODE_NUMBER     : return 12;
            case QRMode.MODE_ALPHA_NUM  : return 11;
            case QRMode.MODE_8BIT_BYTE  : return 16;
            case QRMode.MODE_KANJI      : return 10;
            default :
                throw new Error("mode:" + mode);
            }

        } else if (type < 41) {

            // 27 - 40

            switch(mode) {
            case QRMode.MODE_NUMBER     : return 14;
            case QRMode.MODE_ALPHA_NUM  : return 13;
            case QRMode.MODE_8BIT_BYTE  : return 16;
            case QRMode.MODE_KANJI      : return 12;
            default :
                throw new Error("mode:" + mode);
            }

        } else {
            throw new Error("type:" + type);
        }
    },

    getLostPoint : function(qrCode) {
        
        var moduleCount = qrCode.getModuleCount();
        var lostPoint = 0;
        var row = 0; 
        var col = 0;

        
        // LEVEL1
        
        for (row = 0; row < moduleCount; row++) {

            for (col = 0; col < moduleCount; col++) {

                var sameCount = 0;
                var dark = qrCode.isDark(row, col);

                for (var r = -1; r <= 1; r++) {

                    if (row + r < 0 || moduleCount <= row + r) {
                        continue;
                    }

                    for (var c = -1; c <= 1; c++) {

                        if (col + c < 0 || moduleCount <= col + c) {
                            continue;
                        }

                        if (r === 0 && c === 0) {
                            continue;
                        }

                        if (dark === qrCode.isDark(row + r, col + c) ) {
                            sameCount++;
                        }
                    }
                }

                if (sameCount > 5) {
                    lostPoint += (3 + sameCount - 5);
                }
            }
        }

        // LEVEL2

        for (row = 0; row < moduleCount - 1; row++) {
            for (col = 0; col < moduleCount - 1; col++) {
                var count = 0;
                if (qrCode.isDark(row,     col    ) ) count++;
                if (qrCode.isDark(row + 1, col    ) ) count++;
                if (qrCode.isDark(row,     col + 1) ) count++;
                if (qrCode.isDark(row + 1, col + 1) ) count++;
                if (count === 0 || count === 4) {
                    lostPoint += 3;
                }
            }
        }

        // LEVEL3

        for (row = 0; row < moduleCount; row++) {
            for (col = 0; col < moduleCount - 6; col++) {
                if (qrCode.isDark(row, col) && 
                        !qrCode.isDark(row, col + 1) && 
                         qrCode.isDark(row, col + 2) && 
                         qrCode.isDark(row, col + 3) && 
                         qrCode.isDark(row, col + 4) && 
                        !qrCode.isDark(row, col + 5) && 
                         qrCode.isDark(row, col + 6) ) {
                    lostPoint += 40;
                }
            }
        }

        for (col = 0; col < moduleCount; col++) {
            for (row = 0; row < moduleCount - 6; row++) {
                if (qrCode.isDark(row, col) &&
                        !qrCode.isDark(row + 1, col) &&
                         qrCode.isDark(row + 2, col) &&
                         qrCode.isDark(row + 3, col) &&
                         qrCode.isDark(row + 4, col) &&
                        !qrCode.isDark(row + 5, col) &&
                         qrCode.isDark(row + 6, col) ) {
                    lostPoint += 40;
                }
            }
        }

        // LEVEL4
        
        var darkCount = 0;

        for (col = 0; col < moduleCount; col++) {
            for (row = 0; row < moduleCount; row++) {
                if (qrCode.isDark(row, col) ) {
                    darkCount++;
                }
            }
        }
        
        var ratio = Math.abs(100 * darkCount / moduleCount / moduleCount - 50) / 5;
        lostPoint += ratio * 10;

        return lostPoint;       
    }

};

module.exports = QRUtil;

},
'./index': function(module, exports, require) {
//---------------------------------------------------------------------
// QRCode for JavaScript
//
// Copyright (c) 2009 Kazuhiko Arase
//
// URL: http://www.d-project.com/
//
// Licensed under the MIT license:
//   http://www.opensource.org/licenses/mit-license.php
//
// The word "QR Code" is registered trademark of 
// DENSO WAVE INCORPORATED
//   http://www.denso-wave.com/qrcode/faqpatent-e.html
//
//---------------------------------------------------------------------
// Modified to work in node for this project (and some refactoring)
//---------------------------------------------------------------------

var QR8bitByte = require('./QR8bitByte');
var QRUtil = require('./QRUtil');
var QRPolynomial = require('./QRPolynomial');
var QRRSBlock = require('./QRRSBlock');
var QRBitBuffer = require('./QRBitBuffer');

function QRCode(typeNumber, errorCorrectLevel) {
	this.typeNumber = typeNumber;
	this.errorCorrectLevel = errorCorrectLevel;
	this.modules = null;
	this.moduleCount = 0;
	this.dataCache = null;
	this.dataList = [];
}

QRCode.prototype = {
	
	addData : function(data) {
		var newData = new QR8bitByte(data);
		this.dataList.push(newData);
		this.dataCache = null;
	},
	
	isDark : function(row, col) {
		if (row < 0 || this.moduleCount <= row || col < 0 || this.moduleCount <= col) {
			throw new Error(row + "," + col);
		}
		return this.modules[row][col];
	},

	getModuleCount : function() {
		return this.moduleCount;
	},
	
	make : function() {
		// Calculate automatically typeNumber if provided is < 1
		if (this.typeNumber < 1 ){
			var typeNumber = 1;
			for (typeNumber = 1; typeNumber < 40; typeNumber++) {
				var rsBlocks = QRRSBlock.getRSBlocks(typeNumber, this.errorCorrectLevel);

				var buffer = new QRBitBuffer();
				var totalDataCount = 0;
				for (var i = 0; i < rsBlocks.length; i++) {
					totalDataCount += rsBlocks[i].dataCount;
				}

				for (var x = 0; x < this.dataList.length; x++) {
					var data = this.dataList[x];
					buffer.put(data.mode, 4);
					buffer.put(data.getLength(), QRUtil.getLengthInBits(data.mode, typeNumber) );
					data.write(buffer);
				}
				if (buffer.getLengthInBits() <= totalDataCount * 8)
					break;
			}
			this.typeNumber = typeNumber;
		}
		this.makeImpl(false, this.getBestMaskPattern() );
	},
	
	makeImpl : function(test, maskPattern) {
		
		this.moduleCount = this.typeNumber * 4 + 17;
		this.modules = new Array(this.moduleCount);
		
		for (var row = 0; row < this.moduleCount; row++) {
			
			this.modules[row] = new Array(this.moduleCount);
			
			for (var col = 0; col < this.moduleCount; col++) {
				this.modules[row][col] = null;//(col + row) % 3;
			}
		}
	
		this.setupPositionProbePattern(0, 0);
		this.setupPositionProbePattern(this.moduleCount - 7, 0);
		this.setupPositionProbePattern(0, this.moduleCount - 7);
		this.setupPositionAdjustPattern();
		this.setupTimingPattern();
		this.setupTypeInfo(test, maskPattern);
		
		if (this.typeNumber >= 7) {
			this.setupTypeNumber(test);
		}
	
		if (this.dataCache === null) {
			this.dataCache = QRCode.createData(this.typeNumber, this.errorCorrectLevel, this.dataList);
		}
	
		this.mapData(this.dataCache, maskPattern);
	},

	setupPositionProbePattern : function(row, col)  {
		
		for (var r = -1; r <= 7; r++) {
			
			if (row + r <= -1 || this.moduleCount <= row + r) continue;
			
			for (var c = -1; c <= 7; c++) {
				
				if (col + c <= -1 || this.moduleCount <= col + c) continue;
				
				if ( (0 <= r && r <= 6 && (c === 0 || c === 6) ) || 
                     (0 <= c && c <= 6 && (r === 0 || r === 6) ) || 
                     (2 <= r && r <= 4 && 2 <= c && c <= 4) ) {
					this.modules[row + r][col + c] = true;
				} else {
					this.modules[row + r][col + c] = false;
				}
			}		
		}		
	},
	
	getBestMaskPattern : function() {
	
		var minLostPoint = 0;
		var pattern = 0;
	
		for (var i = 0; i < 8; i++) {
			
			this.makeImpl(true, i);
	
			var lostPoint = QRUtil.getLostPoint(this);
	
			if (i === 0 || minLostPoint >  lostPoint) {
				minLostPoint = lostPoint;
				pattern = i;
			}
		}
	
		return pattern;
	},
	
	createMovieClip : function(target_mc, instance_name, depth) {
	
		var qr_mc = target_mc.createEmptyMovieClip(instance_name, depth);
		var cs = 1;
	
		this.make();

		for (var row = 0; row < this.modules.length; row++) {
			
			var y = row * cs;
			
			for (var col = 0; col < this.modules[row].length; col++) {
	
				var x = col * cs;
				var dark = this.modules[row][col];
			
				if (dark) {
					qr_mc.beginFill(0, 100);
					qr_mc.moveTo(x, y);
					qr_mc.lineTo(x + cs, y);
					qr_mc.lineTo(x + cs, y + cs);
					qr_mc.lineTo(x, y + cs);
					qr_mc.endFill();
				}
			}
		}
		
		return qr_mc;
	},

	setupTimingPattern : function() {
		
		for (var r = 8; r < this.moduleCount - 8; r++) {
			if (this.modules[r][6] !== null) {
				continue;
			}
			this.modules[r][6] = (r % 2 === 0);
		}
	
		for (var c = 8; c < this.moduleCount - 8; c++) {
			if (this.modules[6][c] !== null) {
				continue;
			}
			this.modules[6][c] = (c % 2 === 0);
		}
	},
	
	setupPositionAdjustPattern : function() {
	
		var pos = QRUtil.getPatternPosition(this.typeNumber);
		
		for (var i = 0; i < pos.length; i++) {
		
			for (var j = 0; j < pos.length; j++) {
			
				var row = pos[i];
				var col = pos[j];
				
				if (this.modules[row][col] !== null) {
					continue;
				}
				
				for (var r = -2; r <= 2; r++) {
				
					for (var c = -2; c <= 2; c++) {
					
						if (Math.abs(r) === 2 || 
                            Math.abs(c) === 2 ||
                            (r === 0 && c === 0) ) {
							this.modules[row + r][col + c] = true;
						} else {
							this.modules[row + r][col + c] = false;
						}
					}
				}
			}
		}
	},
	
	setupTypeNumber : function(test) {
	
		var bits = QRUtil.getBCHTypeNumber(this.typeNumber);
        var mod;
	
		for (var i = 0; i < 18; i++) {
			mod = (!test && ( (bits >> i) & 1) === 1);
			this.modules[Math.floor(i / 3)][i % 3 + this.moduleCount - 8 - 3] = mod;
		}
	
		for (var x = 0; x < 18; x++) {
			mod = (!test && ( (bits >> x) & 1) === 1);
			this.modules[x % 3 + this.moduleCount - 8 - 3][Math.floor(x / 3)] = mod;
		}
	},
	
	setupTypeInfo : function(test, maskPattern) {
	
		var data = (this.errorCorrectLevel << 3) | maskPattern;
		var bits = QRUtil.getBCHTypeInfo(data);
        var mod;
	
		// vertical		
		for (var v = 0; v < 15; v++) {
	
			mod = (!test && ( (bits >> v) & 1) === 1);
	
			if (v < 6) {
				this.modules[v][8] = mod;
			} else if (v < 8) {
				this.modules[v + 1][8] = mod;
			} else {
				this.modules[this.moduleCount - 15 + v][8] = mod;
			}
		}
	
		// horizontal
		for (var h = 0; h < 15; h++) {
	
			mod = (!test && ( (bits >> h) & 1) === 1);
			
			if (h < 8) {
				this.modules[8][this.moduleCount - h - 1] = mod;
			} else if (h < 9) {
				this.modules[8][15 - h - 1 + 1] = mod;
			} else {
				this.modules[8][15 - h - 1] = mod;
			}
		}
	
		// fixed module
		this.modules[this.moduleCount - 8][8] = (!test);
	
	},
	
	mapData : function(data, maskPattern) {
		
		var inc = -1;
		var row = this.moduleCount - 1;
		var bitIndex = 7;
		var byteIndex = 0;
		
		for (var col = this.moduleCount - 1; col > 0; col -= 2) {
	
			if (col === 6) col--;
	
			while (true) {
	
				for (var c = 0; c < 2; c++) {
					
					if (this.modules[row][col - c] === null) {
						
						var dark = false;
	
						if (byteIndex < data.length) {
							dark = ( ( (data[byteIndex] >>> bitIndex) & 1) === 1);
						}
	
						var mask = QRUtil.getMask(maskPattern, row, col - c);
	
						if (mask) {
							dark = !dark;
						}
						
						this.modules[row][col - c] = dark;
						bitIndex--;
	
						if (bitIndex === -1) {
							byteIndex++;
							bitIndex = 7;
						}
					}
				}
								
				row += inc;
	
				if (row < 0 || this.moduleCount <= row) {
					row -= inc;
					inc = -inc;
					break;
				}
			}
		}
		
	}

};

QRCode.PAD0 = 0xEC;
QRCode.PAD1 = 0x11;

QRCode.createData = function(typeNumber, errorCorrectLevel, dataList) {
	
	var rsBlocks = QRRSBlock.getRSBlocks(typeNumber, errorCorrectLevel);
	
	var buffer = new QRBitBuffer();
	
	for (var i = 0; i < dataList.length; i++) {
		var data = dataList[i];
		buffer.put(data.mode, 4);
		buffer.put(data.getLength(), QRUtil.getLengthInBits(data.mode, typeNumber) );
		data.write(buffer);
	}

	// calc num max data.
	var totalDataCount = 0;
	for (var x = 0; x < rsBlocks.length; x++) {
		totalDataCount += rsBlocks[x].dataCount;
	}

	if (buffer.getLengthInBits() > totalDataCount * 8) {
		throw new Error("code length overflow. (" + 
            buffer.getLengthInBits() + 
            ">" +  
            totalDataCount * 8 + 
            ")");
	}

	// end code
	if (buffer.getLengthInBits() + 4 <= totalDataCount * 8) {
		buffer.put(0, 4);
	}

	// padding
	while (buffer.getLengthInBits() % 8 !== 0) {
		buffer.putBit(false);
	}

	// padding
	while (true) {
		
		if (buffer.getLengthInBits() >= totalDataCount * 8) {
			break;
		}
		buffer.put(QRCode.PAD0, 8);
		
		if (buffer.getLengthInBits() >= totalDataCount * 8) {
			break;
		}
		buffer.put(QRCode.PAD1, 8);
	}

	return QRCode.createBytes(buffer, rsBlocks);
};

QRCode.createBytes = function(buffer, rsBlocks) {

	var offset = 0;
	
	var maxDcCount = 0;
	var maxEcCount = 0;
	
	var dcdata = new Array(rsBlocks.length);
	var ecdata = new Array(rsBlocks.length);
	
	for (var r = 0; r < rsBlocks.length; r++) {

		var dcCount = rsBlocks[r].dataCount;
		var ecCount = rsBlocks[r].totalCount - dcCount;

		maxDcCount = Math.max(maxDcCount, dcCount);
		maxEcCount = Math.max(maxEcCount, ecCount);
		
		dcdata[r] = new Array(dcCount);
		
		for (var i = 0; i < dcdata[r].length; i++) {
			dcdata[r][i] = 0xff & buffer.buffer[i + offset];
		}
		offset += dcCount;
		
		var rsPoly = QRUtil.getErrorCorrectPolynomial(ecCount);
		var rawPoly = new QRPolynomial(dcdata[r], rsPoly.getLength() - 1);

		var modPoly = rawPoly.mod(rsPoly);
		ecdata[r] = new Array(rsPoly.getLength() - 1);
		for (var x = 0; x < ecdata[r].length; x++) {
            var modIndex = x + modPoly.getLength() - ecdata[r].length;
			ecdata[r][x] = (modIndex >= 0)? modPoly.get(modIndex) : 0;
		}

	}
	
	var totalCodeCount = 0;
	for (var y = 0; y < rsBlocks.length; y++) {
		totalCodeCount += rsBlocks[y].totalCount;
	}

	var data = new Array(totalCodeCount);
	var index = 0;

	for (var z = 0; z < maxDcCount; z++) {
		for (var s = 0; s < rsBlocks.length; s++) {
			if (z < dcdata[s].length) {
				data[index++] = dcdata[s][z];
			}
		}
	}

	for (var xx = 0; xx < maxEcCount; xx++) {
		for (var t = 0; t < rsBlocks.length; t++) {
			if (xx < ecdata[t].length) {
				data[index++] = ecdata[t][xx];
			}
		}
	}

	return data;

};

module.exports = QRCode;

}
  };
  const cache = Object.create(null);
  function require(id) {
    if (!cache[id]) {
      const module = {exports: {}};
      cache[id] = module;
      modules[id](module, module.exports, require);
    }
    return cache[id].exports;
  }
  return {QRCode:require('./index'),level:require('./QRErrorCorrectLevel').M};
})();
function createSetupQR(address) {
  // Only ASCII filter identifiers are encoded. Four-module quiet zone.
  const qr = new MillerQR.QRCode(-1, MillerQR.level);
  qr.addData(address);
  qr.make();
  const scale = 5, count = qr.getModuleCount(), margin = 4;
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = (count + margin * 2) * scale;
  canvas.setAttribute('role','img');
  canvas.setAttribute('aria-label','QR code for the shareable MillerDNS setup URL');
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = '#fff'; ctx.fillRect(0,0,canvas.width,canvas.height);
  ctx.fillStyle = '#000';
  for (let row=0; row<count; row++) for (let col=0; col<count; col++)
    if (qr.isDark(row,col)) ctx.fillRect((col+margin)*scale,(row+margin)*scale,scale,scale);
  return canvas;
}

"use strict";
(() => {
  const $ = (s) => document.querySelector(s);
  const el = (tag, props = {}, ...kids) => {
    const n = Object.assign(document.createElement(tag), props);
    n.append(...kids);
    return n;
  };
  const num = (n) => Number(n || 0).toLocaleString("en-GB");
  const size = (b) => b < 1048576 ? `${Math.max(1, Math.round(b / 1024))} KB` : `${(b / 1048576).toFixed(1)} MB`;
  const day = (t) => t ? new Date(t).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : "Not stated";
  const ago = (t) => {
    const h = Math.max(0, Math.floor((Date.now() - new Date(t)) / 36e5));
    return h < 1 ? "less than an hour ago" : h < 48 ? `${h} hour${h === 1 ? "" : "s"} ago` : `${Math.floor(h / 24)} days ago`;
  };
  const short = (p) => p.name.replace("MillerDNS ", "");
  const https = (url) => typeof url === "string" && /^https:\/\//i.test(url);
  const grouped = (all) => {
    const out = new Map();
    all.forEach((name) => {
      if (!name) return;
      const [head, tail] = name.split(": ");
      out.set(head, [...(out.get(head) || []), ...(tail ? [tail] : [])]);
    });
    return [...out].map(([h,t]) => t.length ? `${h}: ${t.join(", ")}` : h).join("; ");
  };
  const toggle = $("#theme-toggle");
  function applyTheme(dark) {
    document.documentElement.dataset.theme = dark ? "dark" : "light";
    toggle.firstElementChild.textContent = dark ? "☀" : "☾";
    toggle.setAttribute("aria-label", dark ? "Switch to light mode" : "Switch to dark mode");
    toggle.setAttribute("aria-pressed", String(dark));
  }
  let prefersDark = true;
  try { prefersDark = localStorage.getItem("millerdns-theme") !== "light"; } catch { /* Storage may be unavailable. */ }
  applyTheme(prefersDark);
  toggle.addEventListener("click", () => {
    const dark = document.documentElement.dataset.theme !== "dark";
    applyTheme(dark);
    try { localStorage.setItem("millerdns-theme", dark ? "dark" : "light"); } catch { /* Still works without storage. */ }
  });

  async function copy(text, done) {
    let success = true;
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      const t = el("textarea", { value: text });
      (document.querySelector("dialog[open]") || document.body).append(t);
      t.select();
      try { success = document.execCommand("copy"); } catch { success = false; }
      t.remove();
    }
    (document.querySelector("dialog[open]") ? $("#dialog-status") : $("#said")).textContent = success ? done : "Could not copy. Select the link and copy it yourself.";
    return success;
  }

  function start(s) {
    const preview = s.preview !== false || s.live !== true;
    const plannedUrl = (p) => /^[a-z0-9-]+$/.test(p.id) ? `https://dns.miller.host/filters/${p.id}.txt` : null;
    const url = (p) => !preview && plannedUrl(p) && p.url === plannedUrl(p) ? p.url : null;
    const endpoint = (p) => {
      const actual = url(p);
      if (actual) return el("a", {className:"subscription-url",href:actual,textContent:actual});
      const planned = plannedUrl(p);
      return planned ? el("div", {className:"planned-endpoint"},el("span",{className:"endpoint-label",textContent:"Planned URL · not active"}),el("code",{className:"subscription-url",textContent:planned})) : el("span",{textContent:"Link available at launch"});
    };
    const repo = /^[\w.-]+\/[\w.-]+$/.test(s.repository || "") ? s.repository : "milleruk/adguard-filter-list";
    const tested = day(s.checked);
    const by = Object.fromEntries(s.profiles.map(p => [p.id,p]));
    const parent = {};
    s.profiles.forEach(p => (p.includes || []).forEach(c => { parent[c] = p.id; }));

    function copyButton(p, label = "Copy") {
      const subscription = url(p);
      const b = el("button", { className: "copy-button", type: "button", textContent: subscription ? label : "At launch", disabled: !subscription });
      b.setAttribute("aria-label", subscription ? `Copy ${p.name} link` : `${p.name} link not available yet`);
      if (subscription) b.onclick = async () => {
        if (await copy(subscription, `${p.name} link copied.`)) {
          b.textContent = "Copied";
          setTimeout(() => { b.textContent = label; }, 2000);
        }
      };
      return b;
    }

    $("#preview").hidden = !preview;
    $("#beta").hidden = preview || s.migrated === true;
    $("#setup-intro").textContent = preview ? "Once subscriptions launch, add your selected links to your existing installation." : "Add your selected subscription links to your existing installation. Start with Standard and Shield.";

    $("#metric-profiles").textContent = num(s.profiles.length);
    $("#metric-hosts").textContent = num(s.totals.hosts_tested);
    $("#metric-sources").textContent = num(s.sources.length);
    $("#build").textContent = preview ? `Test build · ${tested}` : `Last checked ${ago(s.checked)}`;
    $("#metric-note").textContent = preview ? "Validation snapshot, not live production figures." : "Published build validation.";
    const profileTags = {standard:"Recommended",pro:"Enhanced",ultimate:"Advanced"};
    for (const p of s.profiles.filter(x => x.type === "base")) {
      $("#mains").append(el("label", { className:"main" },
        el("input", { type:"radio", name:"main", value:p.id, checked:p.id === "standard" }),
        el("span", { className:`profile-tag${p.id === "standard" ? " recommended" : ""}`, textContent:profileTags[p.id] || "Primary" }),
        el("span", { className:"words" },
          el("b", { textContent:short(p) }),
          el("span", { textContent:p.description }),
          el("span", { className:"who", textContent:p.audience })),
        el("span", { className:"profile-count", textContent:`${num(p.rules)} rules${preview ? " · test build" : ""}` })
      ));
    }
    const addon = (p, container) => {
      const bundle = (p.includes || []).length > 0;
      let description = p.description;
      if (p.id === "bypass") description = "Blocks known VPN, proxy, Tor and encrypted DNS endpoints, including iCloud Private Relay.";
      const label = el("label", { className:"extra" + (parent[p.id] ? " sub" : "") },
        el("input", { type:"checkbox", value:p.id, checked:p.id === "shield" }),
        el("span", {},
          el("b", { textContent:short(p) }),
          el("span", { className:"extra-description", textContent:description }),
          el("span", { className:"who", textContent:p.audience }),
          ...(bundle ? [el("span",{className:"extra-type",textContent:`Bundle · includes ${p.includes.length} filters`})] :
          p.id === "shield" ? [el("span",{className:"extra-type",textContent:"Recommended add-on"})] : []),
          el("span",{className:"inclusion",hidden:true})
        ), el("span",{className:"extra-count",textContent:num(p.rules)}));
      label.dataset.id = p.id;
      container.append(label);
    };
    const groupSpecs = [
      ["Security", ["shield"]],
      ["Family & content", ["family", "adult", "gambling", "dating"]],
      ["Devices & network", ["iot", "bypass"]],
      ["Regional protection", ["regional", "regional-china", "regional-vietnam", "regional-poland"]]
    ];
    const groupedIds = new Set(groupSpecs.flatMap(g => g[1]));
    const otherIds = s.profiles.filter(p => p.type === "addon" && !groupedIds.has(p.id)).map(p => p.id);
    if (otherIds.length) groupSpecs.push(["Other protection", otherIds]);
    for (const [title, ids] of groupSpecs) {
      const container = el("div", {className:"extra-group-items"});
      ids.filter(id => by[id]?.type === "addon").forEach(id => addon(by[id], container));
      if (container.childElementCount) $("#extras").append(el("section", {className:"extra-group"}, el("h3", {textContent:title}), container));
    }
    const addonInputs = () => [...document.querySelectorAll("#extras input")];
    const mainInputs = () => [...document.querySelectorAll("#mains input")];
    const currentIds = () => [...mainInputs().filter(i => i.checked), ...addonInputs().filter(i => i.checked && !i.disabled)].map(i => i.value);
    const presets = [
      ["Everyday", "Standard + Shield", ["standard","shield"]],
      ["Family", "Standard + Shield + Family", ["standard","shield","family"]],
      ["Smart home", "Standard + Shield + IoT", ["standard","shield","iot"]],
      ["Maximum", "Ultimate + Shield", ["ultimate","shield"]]
    ];
    const sameIds = (a,b) => a.length === b.length && a.every(id => b.includes(id));
    const saved = () => { try { return localStorage.getItem("millerdns-setup-v1"); } catch { return null; } };
    const messages = ids => [
      ids.includes("ultimate") ? "Ultimate can break app or site features. Test essential services before using it network-wide." : "",
      ids.includes("bypass") ? "Bypass may disrupt VPNs, encrypted DNS and iCloud Private Relay." : "",
      (ids.includes("family") || ids.includes("adult")) ? "Content filtering is not a substitute for device-level parental controls." : ""
    ].filter(Boolean);
    function validateIds(ids) {
      if (!Array.isArray(ids) || ids.length === 0 || ids.some(id => typeof id !== "string" || !Object.hasOwn(by,id)))
        throw Error("Unknown or missing filter in setup.");
      const unique = [...new Set(ids)];
      if (unique.filter(id => by[id].type === "base").length !== 1)
        throw Error("Choose exactly one main profile: Standard, Pro or Ultimate.");
      return unique.filter(id => !parent[id] || !unique.includes(parent[id]));
    }
    function applyIds(ids) {
      const valid = validateIds(ids);
      mainInputs().forEach(i => { i.checked = valid.includes(i.value); });
      addonInputs().forEach(i => { i.disabled = false; i.checked = valid.includes(i.value); delete i.dataset.was; });
      refresh();
    }
    function parseSetup(text) {
      const t = text.trim();
      if (t.startsWith("millerdns:")) return validateIds(t.slice(10).split("+"));
      if (/^https:\/\/dns\.miller\.host\/#setup=/.test(t)) return validateIds(t.split("#setup=")[1].split("+"));
      const urls = t.split(/\s+/).filter(Boolean);
      return validateIds(urls.map(u => {
        const p = s.profiles.find(p => plannedUrl(p) === u);
        if (!p) throw Error("Paste a MillerDNS setup link, setup code or individual subscription URLs.");
        return p.id;
      }));
    }
    const setupCode = ids => "millerdns:" + ids.join("+");
    const shareUrl = ids => "https://dns.miller.host/#setup=" + ids.join("+");
    function downloadUrls(ids) {
      const urls = ids.map(id => url(by[id]));
      if (!urls.every(Boolean)) return;
      const address = URL.createObjectURL(new Blob([urls.join("\n") + "\n"], {type:"text/plain"}));
      const a = el("a", {href:address, download:"MillerDNS-subscription-URLs.txt"});
      // This contains subscription addresses only, not combined filter rules.
      document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(address), 1000);
    }
    const dialog = $("#setup-dialog"), body = $("#dialog-body");
    const dialogMessage = message => { $("#dialog-status").textContent = message; };
    const action = (label, fn, primary=false) => {
      const b = el("button", {type:"button", className:"button "+(primary?"primary":"secondary"), textContent:label});
      b.onclick = fn; return b;
    };
    function showDialog(title, ...contents) {
      $("#dialog-title").textContent = title; body.replaceChildren(...contents); dialogMessage("");
      if (!dialog.open) dialog.showModal();
    }
    function done() { dialog.close(); }
    $("#dialog-close").onclick = done;
    const actions = (...buttons) => el("div", {className:"dialog-actions"}, ...buttons);
    const help = textContent => el("p", {className:"dialog-help", textContent});
    function warningBox(ids) {
      const warning = messages(ids);
      return el("div",{className:"setup-warnings",hidden:!warning.length}, ...warning.map(textContent => el("p",{textContent})));
    }
    function showReview() {
      const ids = currentIds(), profiles = ids.map(id=>by[id]);
      const copyLinks = action(preview ? "Subscriptions open at launch" : "Copy all URLs",
        () => copy(profiles.map(url).join("\n"),"Subscription URLs copied."), true);
      copyLinks.disabled = !profiles.every(p => url(p));
      showDialog("Review your setup",
        help(preview ? "Planned addresses are for reference only." : "Add each selected URL separately in AdGuard Home → Filters → Blocklists. Update the filters and check the query log."),
        el("ul",{className:"dialog-list"},...profiles.map(p=>el("li",{},copyButton(p),el("strong",{textContent:p.name}),endpoint(p)))),
        warningBox(ids), actions(action("Back",done), copyLinks));
    }
    function showShare() {
      const ids = currentIds(), address = shareUrl(ids);
      const field = el("textarea",{className:"dialog-textarea",readOnly:true,value:address,rows:3});
      field.setAttribute("aria-label","Shareable configuration URL");
      const qr = createSetupQR(address);
      showDialog("Share your setup",help("Scan the QR code or open the link on another device. It selects the same individual lists; it does not change AdGuard Home."),
        el("div",{className:"dialog-qr"},qr),field,
        actions(action("Copy setup code",()=>copy(setupCode(ids),"Setup code copied.")),action("Copy share link",()=>copy(address,"Share link copied."),true)));
    }
    function showImport() {
      const field = el("textarea",{className:"dialog-textarea",placeholder:"millerdns:ultimate+shield",rows:4});
      field.setAttribute("aria-label","Setup link, code or subscription URLs");
      showDialog("Import setup",help("Paste a shared MillerDNS link, a setup code or subscription URLs. Exactly one main profile is required."),field,
        actions(action("Cancel",done),action("Apply setup",()=>{try{applyIds(parseSetup(field.value));done();$("#said").textContent="Setup imported.";}catch(e){dialogMessage(e.message);}},true)));
      field.focus();
    }
    function wizard() {
      let tier = currentIds().find(id=>by[id].type==="base"), extras = new Set(currentIds().filter(id=>by[id].type==="addon"));
      const option = (p,input) => el("label",{className:"dialog-option"},input,el("div",{},el("strong",{textContent:short(p)}),el("span",{textContent:p.description})));
      function first() {
        const inputs = mainInputs().map(i=>el("input",{type:"radio",name:"wizard-tier",value:i.value,checked:i.value===tier}));
        showDialog("Choose your protection level",help("Step 1 of 2 · Start with Standard for the least disruption."),
          ...inputs.map(i=>option(by[i.value],i)),actions(action("Cancel",done),action("Next →",()=>{tier=inputs.find(i=>i.checked).value;second();},true)));
      }
      function second() {
        const inputs = ["shield","family","iot","bypass","regional"].filter(id=>by[id]).map(id=>el("input",{type:"checkbox",value:id,checked:extras.has(id)}));
        const capture = () => inputs.forEach(i=>i.checked?extras.add(i.value):extras.delete(i.value));
        showDialog("Choose additional protection",help("Step 2 of 2 · You can fine-tune individual add-ons afterwards."),
          ...inputs.map(i=>option(by[i.value],i)),actions(action("Back",()=>{capture();first();}),action("Apply setup →",()=>{capture();applyIds([tier,...extras]);done();$("#choose").scrollIntoView();},true)));
      }
      first();
    }
    for (const [name,description,ids] of presets) {
      if (!ids.every(id => by[id])) continue;
      const b=el("button",{type:"button",className:"preset-button"},el("strong",{textContent:name}),el("span",{textContent:description}));
      b.dataset.ids=ids.join("+"); b.onclick=()=>applyIds(ids); $("#quick-presets").append(b);
    }
    $("#extra-search").addEventListener("input",()=>{
      const q=$("#extra-search").value.trim().toLowerCase();
      for (const group of document.querySelectorAll(".extra-group")) {
        for (const row of group.querySelectorAll(".extra")) row.hidden=!row.textContent.toLowerCase().includes(q);
        group.hidden=[...group.querySelectorAll(".extra")].every(row=>row.hidden);
      }
      $("#no-extras").hidden=[...document.querySelectorAll(".extra-group")].some(g=>!g.hidden);
    });
    $("#reset-setup").onclick=()=>applyIds(["standard","shield"].filter(id=>by[id]));
    $("#review-setup").onclick=showReview;
    $("#share-setup").onclick=showShare;
    $("#import-setup").onclick=showImport;
    $("#download-urls").onclick=()=>downloadUrls(currentIds());
    $("#save-setup").onclick=()=>{try{localStorage.setItem("millerdns-setup-v1",setupCode(currentIds()));$("#load-setup").disabled=false;$("#said").textContent="Setup saved on this device.";}catch{$("#said").textContent="Storage unavailable. Copy a share link instead.";}};
    $("#load-setup").onclick=()=>{try{applyIds(parseSetup(saved()||""));$("#said").textContent="Saved setup loaded.";}catch{$("#said").textContent="No valid saved setup."; }};
    $("#wizard-start").disabled=false; $("#wizard-start").onclick=wizard;
    const restoreShared = () => {
      if (!location.hash.startsWith("#setup=")) return;
      try { applyIds(parseSetup(shareUrl(location.hash.slice(7).split("+")))); $("#said").textContent="Shared setup loaded."; }
      catch { $("#said").textContent="The shared setup is invalid; the current selection was retained."; }
    };
    window.addEventListener("hashchange",restoreShared);
    $("#mobile-setup").hidden=false;
    const refresh = () => {
      // A bundle contains its components; retain the user's previous choices when unselecting it.
      document.querySelectorAll("#extras input").forEach(i => {
        const up = parent[i.value] && document.querySelector(`#extras input[value="${CSS.escape(parent[i.value])}"]`);
        if (!up) return;
        if (up.checked && !i.disabled) i.dataset.was = i.checked ? "1" : "";
        if (!up.checked && i.disabled) i.checked = i.dataset.was === "1";
        i.disabled = up.checked;
        if (up.checked) i.checked = true;
        const note = i.closest(".extra").querySelector(".inclusion");
        note.hidden = !up.checked; note.textContent = up.checked ? "Included in " + short(by[parent[i.value]]) : "";
      });
      const main = $("#mains input:checked");
      if (!main) return;
      const chosen = [main.value, ...[...document.querySelectorAll("#extras input:checked:not(:disabled)")].map(i => i.value)].map(i => by[i]);
      const total = chosen.reduce((a,p)=>a+p.rules,0), bytes = chosen.reduce((a,p)=>a+p.bytes,0);
      $("#total").textContent = `${chosen.length} list${chosen.length === 1 ? "" : "s"} · ${num(total)} rules`;
      $("#total-note").textContent = `${preview ? "Test build" : "Selected lists"} · Rules are summed and may overlap; downloads are not RAM usage.`;
      $("#count-lists").textContent = num(chosen.length);
      $("#count-rules").textContent = num(total);
      $("#count-size").textContent = size(bytes);
      $("#mobile-count").textContent = chosen.length + (chosen.length===1?" list selected":" lists selected");
      $("#mobile-rules").textContent = num(total) + " summed rules";
      for (const b of $("#quick-presets").querySelectorAll("button")) b.setAttribute("aria-pressed",String(sameIds(b.dataset.ids.split("+"),chosen.map(p=>p.id))));
      $("#setup-warnings").replaceChildren(...messages(chosen.map(p=>p.id)).map(textContent=>el("p",{textContent})));
      $("#setup-warnings").hidden=!$("#setup-warnings").childElementCount;
      $("#load-setup").disabled=!saved();
      $("#links").replaceChildren(...chosen.map(p => el("li",{},
        el("div",{},el("strong",{textContent:p.name}),copyButton(p)),
        endpoint(p),
        el("span",{textContent:`${num(p.rules)} rules · ${size(p.bytes)}`})
      )));
      const links = chosen.map(url);
      const ready = links.every(Boolean);
      const all = $("#copy-all");
      all.disabled = !ready;
      $("#download-urls").disabled = !ready;
      all.textContent = ready ? "Copy subscription links" : "Subscriptions open at launch";
      all.onclick = ready ? () => copy(links.join("\n"), chosen.length===1 ? "Link copied." : `${chosen.length} links copied, one per line.`) : null;
      $("#said").textContent = "";
    };
    $("#choose").addEventListener("change", refresh);
    $("#choose").addEventListener("submit", e => e.preventDefault());
    refresh();
    restoreShared();

    const names = Object.fromEntries(s.sources.map(x=>[x.id,x.name]));
    $("#tested").textContent = preview ? `Validation snapshot from ${tested}. Rule counts and sizes are test figures and may change before launch. Planned URLs are shown for reference only.` : `Published build · ${tested}`;
    if (!preview) {
      $("#source-heading").textContent = "Updated";
      $("#source-heading").after(el("th",{scope:"col",textContent:"Status"}));
    }
    $("#lists tbody").append(...s.profiles.map(p=>el("tr",{},
      el("th",{scope:"row"},p.name,el("small",{textContent:p.id === "bypass" ? "Blocks known bypass-service domains." : p.description}),endpoint(p)),
      el("td",{className:"n",textContent:num(p.rules)}),
      el("td",{className:"n",textContent:size(p.bytes)}),
      ...(preview ? [el("td",{textContent:grouped(p.sources.map(i=>names[i]))})] :
        [el("td",{textContent:day(p.updated)}),el("td",{className:p.state==="passed"?"ok":"warn",textContent:p.state==="passed"?"Passed":"On hold · last good build"})]),
      el("td",{},copyButton(p,"Copy link"))
    )));
    const bad = s.sources.filter(x=>x.status!=="fresh");
    const fresh = s.sources.length-bad.length;
    $("#health").textContent = preview ? `${fresh} of ${s.sources.length} sources downloaded normally in the test build.` :
      bad.length ? `${fresh} of ${s.sources.length} sources updated normally. Last-good cached copies are in use for ${bad.map(x=>x.name).join(", ")}.` :
      `All ${s.sources.length} sources updated normally at the last check.`;
    $("#sources tbody").append(...s.sources.map(x=>el("tr",{},
      el("th",{scope:"row"},https(x.homepage)?el("a",{href:x.homepage,textContent:x.name}):x.name,x.role==="reference"?el("small",{textContent:"Reference only; not included in any filter."}):""),
      el("td",{textContent:x.licence}),
      el("td",{className:"n",textContent:num(x.rules)}),
      el("td",{textContent:day(x.updated)}),
      el("td",{className:x.status==="fresh"?"ok":"warn",textContent:x.status==="fresh"?(preview?"Available":"Updated"):`Last-good copy${x.problem ? " · "+x.problem : ""}`})
    )));
    if (preview) {
      $("#repo").href=`https://github.com/${repo}/tree/v2-development`;
      $("#stats").textContent=`Validation results from ${tested}: ${s.profiles.length} profiles from ${num(s.totals.source_rules)} source rules; ${num(s.totals.hosts_tested)} everyday hostnames tested against Standard. Real-device trial remains part of launch validation.`;
      return;
    }
    $("#legacy").replaceChildren(s.migrated ? "The legacy address now supplies MillerDNS Standard: " : "The original address continues serving the old list until an announced migration: ",el("code",{textContent:s.legacy_url || ""}));
    $("#repo").href=`https://github.com/${repo}`;
    $("#report").href=`https://github.com/${repo}/issues/new?template=wrongly-blocked.yml`;
    $("#report").textContent="Report a false positive";
    $("#report").removeAttribute("aria-disabled");
    $(".source-badge").textContent="Published build";
    $("#stats").textContent=`This build has ${num(s.totals.rules)} total rules across ${s.profiles.length} lists, from ${num(s.totals.source_rules)} source rules. ${num(s.totals.hosts_tested)} everyday services were tested.`;
    if (/^https:\/\/github\.com\//.test(s.run_url || "")) $("#stats").append(" ",el("a",{href:s.run_url,textContent:"See the build."}));
    const say = (message,badStatus) => { $("#build").textContent=message; $("#build").classList.toggle("bad",badStatus); };
    const held=s.profiles.filter(p=>p.state!=="passed").length;
    const old=Date.now()-new Date(s.checked)>48*36e5;
    const checked=`Last checked ${ago(s.checked)}`;
    say(old?`${checked} · May be stale`:held?`${checked} · ${held} on hold`:`${checked} · All passed`,old||held>0);
    fetch(`https://api.github.com/repos/${repo}/actions/workflows/v2-build.yml/runs?branch=main&status=completed&per_page=1`)
      .then(r=>r.ok?r.json():null).then(d=>{
        const run=d&&d.workflow_runs&&d.workflow_runs[0];
        if(run&&run.conclusion!=="success")say(`${checked} · latest build failed · Last-good build retained`,true);
      }).catch(()=>{});
  }

  const failed = () => {
    $("#build").textContent="Validation details could not be loaded. Reload to try again.";
    $("#build").classList.add("bad");
    $("#choose").hidden=true;
    $("#mobile-setup").hidden=true;
    $("#wizard-start").disabled=true;
  };
  if(window.__STATUS__) {
    try { start(window.__STATUS__); } catch { failed(); }
  } else fetch("status.json",{cache:"no-cache"}).then(r=>{
    if(!r.ok)throw new Error("Status unavailable");
    return r.json();
  }).then(start).catch(failed);
})();
