package com.example.carwithin

import java.nio.ByteBuffer
import java.nio.ByteOrder
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * 春风 450CL-C 圆形仪表：EasyConn/PXC，仪表协商 544×512@30，热点网关固定 192.168.49.1。
 * 协议细节（反向通道初始化 + 2 秒保活、10920 重连）沿用 iOS 实车验证过的实现。
 */
class Cfmoto450ClcTest {
    private val model = InstrumentModel.CFMOTO_450CLC

    @Test
    fun presetUsesTheNegotiatedCanvasAndOwnTransport() {
        val profile = model.profile!!
        assertEquals(544, profile.width())
        assertEquals(512, profile.height())
        assertEquals(30, profile.fps())
        assertEquals(StreamProfile.Transport.CFMOTO_450CLC_TCP, profile.transport())
        assertTrue(profile.easyConn())
        assertTrue(profile.cfmoto450CLC())
        assertFalse(profile.hondaWake())
        assertFalse(profile.hondaTft())
    }

    @Test
    fun hotspotIsFoundByGatewayWithoutReadingTheSsid() {
        assertEquals("192.168.49.1", model.apGateway)
        assertFalse(model.usesNamedAp)
        assertTrue(model.supportsAp)
        // Other CFMOTO presets keep the SSID-based hotspot check.
        assertTrue(InstrumentModel.CFMOTO_500SR.usesNamedAp)
    }

    @Test
    fun encodedProfileRoundTripsWithTheNewTransport() {
        val profile = model.profile!!
        assertEquals(profile, StreamProfile.decode(profile.encode()))
    }

    @Test
    fun captureReplyEchoesTheDashSize() {
        val request = ByteBuffer.allocate(30).order(ByteOrder.LITTLE_ENDIAN)
            .putShort(544).putShort(512).putInt(30).putInt(0)
        val reply = ByteBuffer.wrap(TailingConnection.easyConnCaptureReply(request.array())).order(ByteOrder.LITTLE_ENDIAN)
        assertEquals(2, reply.getInt(0))
        assertEquals(544, reply.getShort(4).toInt())
        assertEquals(512, reply.getShort(6).toInt())
    }
}
